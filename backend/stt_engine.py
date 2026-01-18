# Speech-to-Text Engine using Whisper

import asyncio
import tempfile
import os
import wave
import struct
from typing import Optional

class STTEngine:
    """Speech-to-Text using OpenAI Whisper (runs locally)"""
    
    
    def __init__(self, model_size: str = "small"):
        """
        Initialize Whisper STT
        Model sizes: tiny, base, small, medium, large
        Smaller = faster, Larger = more accurate. 'small' is good for multilingual.
        """
        self.model_size = model_size
        self.model = None
        self._ready = False
        self._load_model()
    
    def _load_model(self):
        """Load Whisper model"""
        try:
            import whisper
            print(f"[STT] Loading Whisper {self.model_size} model...")
            self.model = whisper.load_model(self.model_size)
            self._ready = True
            print(f"[STT] Whisper {self.model_size} model loaded successfully!")
        except ImportError:
            print("[STT] Whisper not installed. Install with: pip install openai-whisper")
            self._ready = False
        except Exception as e:
            print(f"[STT] Error loading Whisper: {e}")
            self._ready = False
    
    def is_ready(self) -> bool:
        return self._ready
    
    async def transcribe(self, audio_bytes: bytes, language: str = None) -> Optional[str]:
        """
        Transcribe audio bytes to text
        
        Args:
            audio_bytes: Raw audio data (WAV format expected)
            language: Optional language code (e.g., 'en', 'hi', 'ta')
        
        Returns:
            Transcribed text or None if failed
        """
        if not self._ready:
            print("[STT] Model not ready")
            return None
        
        try:
            # Save audio to temp file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                tmp_path = tmp.name
                tmp.write(audio_bytes)
            
            # Transcribe
            result = await asyncio.to_thread(
                self._transcribe_file,
                tmp_path,
                language
            )
            
            # Cleanup
            os.unlink(tmp_path)
            
            return result
            
        except Exception as e:
            print(f"[STT] Transcription error: {e}")
            return None
    
    def _transcribe_file(self, file_path: str, language: str = None) -> str:
        """Internal transcription method"""
        options = {
            "fp16": False,  # Use FP32 for CPU
        }
        
        if language:
            options["language"] = language
        
        result = self.model.transcribe(file_path, **options)
        
        # Log detected language if not specified
        if not language and "language" in result:
            print(f"[STT] Detected language: {result['language']}")
        
        return result["text"].strip()
    
    async def transcribe_streaming(self, audio_chunks: list) -> Optional[str]:
        """
        Transcribe streaming audio chunks
        Combines chunks and transcribes as one
        """
        if not audio_chunks:
            return None
        
        # Combine all chunks
        combined = b''.join(audio_chunks)
        return await self.transcribe(combined)


class RealtimeSTT:
    """
    Realtime speech-to-text with voice activity detection
    For more responsive transcription
    """
    
    def __init__(self, stt_engine: STTEngine):
        self.stt = stt_engine
        self.buffer = []
        self.silence_threshold = 500  # milliseconds of silence before transcribing
        self.last_voice_time = 0
    
    async def add_chunk(self, audio_chunk: bytes) -> Optional[str]:
        """
        Add audio chunk and return transcription if speech ended
        """
        import time
        
        # Simple energy-based VAD
        if self._has_voice(audio_chunk):
            self.buffer.append(audio_chunk)
            self.last_voice_time = time.time()
            return None
        else:
            # Check if silence threshold exceeded
            if self.buffer and (time.time() - self.last_voice_time) * 1000 > self.silence_threshold:
                # Transcribe buffered audio
                audio_data = b''.join(self.buffer)
                self.buffer = []
                return await self.stt.transcribe(audio_data)
            return None
    
    def _has_voice(self, audio_chunk: bytes) -> bool:
        """Simple voice activity detection based on audio energy"""
        try:
            # Assuming 16-bit PCM audio
            samples = struct.unpack(f"{len(audio_chunk)//2}h", audio_chunk)
            energy = sum(abs(s) for s in samples) / len(samples)
            return energy > 500  # Threshold for voice detection
        except:
            return True  # Assume voice if can't detect
    
    def reset(self):
        """Reset the buffer"""
        self.buffer = []
