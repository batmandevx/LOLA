# Text-to-Speech Engine using Piper TTS

import asyncio
import subprocess
import tempfile
import os
import wave
from typing import Optional
import struct

class TTSEngine:
    """Text-to-Speech using Piper TTS (runs locally)"""
    
    def __init__(self):
        """Initialize Piper TTS"""
        self._ready = False
        self.voice = "en_US-amy-medium"  # Natural female voice
        self.sample_rate = 22050
        self._check_piper()
    
    def _check_piper(self):
        """Check if Piper is available"""
        try:
            # Try to run piper --help
            result = subprocess.run(
                ["piper", "--help"],
                capture_output=True,
                text=True
            )
            self._ready = True
            print("[TTS] Piper TTS is available")
        except FileNotFoundError:
            print("[TTS] Piper not found. Using fallback TTS.")
            self._ready = False
            self._setup_fallback()
    
    def _setup_fallback(self):
        """Setup fallback TTS using pyttsx3 or edge-tts"""
        try:
            import edge_tts
            self._fallback = "edge_tts"
            self._ready = True
            print("[TTS] Using edge-tts as fallback")
        except ImportError:
            try:
                import pyttsx3
                self._fallback = "pyttsx3"
                self._ready = True
                print("[TTS] Using pyttsx3 as fallback")
            except ImportError:
                self._fallback = None
                print("[TTS] No TTS engine available")
    
    def is_ready(self) -> bool:
        return self._ready
    
    async def synthesize(self, text: str, voice: str = None) -> bytes:
        """
        Synthesize text to speech
        
        Args:
            text: Text to convert to speech
            voice: Optional voice override
        
        Returns:
            WAV audio bytes
        """
        if not self._ready:
            return self._generate_silence(1.0)  # Return silence if not ready
        
        try:
            if hasattr(self, '_fallback') and self._fallback:
                return await self._synthesize_fallback(text)
            else:
                return await self._synthesize_piper(text, voice or self.voice)
        except Exception as e:
            print(f"[TTS] Synthesis error: {e}")
            return self._generate_silence(1.0)
    
    async def _synthesize_piper(self, text: str, voice: str) -> bytes:
        """Synthesize using Piper TTS"""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Run piper
            process = await asyncio.create_subprocess_exec(
                "piper",
                "--model", voice,
                "--output_file", tmp_path,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            await process.communicate(input=text.encode())
            
            # Read the generated audio
            with open(tmp_path, "rb") as f:
                audio_data = f.read()
            
            return audio_data
            
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    async def _synthesize_fallback(self, text: str) -> bytes:
        """Synthesize using fallback TTS"""
        if self._fallback == "edge_tts":
            return await self._synthesize_edge_tts(text)
        elif self._fallback == "pyttsx3":
            return await asyncio.to_thread(self._synthesize_pyttsx3, text)
        else:
            return self._generate_silence(1.0)
    
    async def _synthesize_edge_tts(self, text: str) -> bytes:
        """Synthesize using Edge TTS (Microsoft voices, free)"""
        import edge_tts
        
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Use a natural female voice with faster rate
            communicate = edge_tts.Communicate(
                text, 
                "en-GB-SoniaNeural",
                rate="+15%"  # Slightly faster for natural flow
            )
            await communicate.save(tmp_path)
            print(f"[TTS] Saved audio to {tmp_path}, size: {os.path.getsize(tmp_path)} bytes")
            
            # Return MP3 directly - browsers can play it natively
            with open(tmp_path, "rb") as f:
                audio_data = f.read()
            print(f"[TTS] MP3 audio ready, size: {len(audio_data)} bytes")
            return audio_data
            
        except Exception as e:
            print(f"[TTS] Edge TTS error: {e}")
            import traceback
            traceback.print_exc()
            return self._generate_silence(1.0)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    async def _mp3_to_wav(self, mp3_path: str) -> bytes:
        """Convert MP3 to WAV using ffmpeg or pydub"""
        try:
            from pydub import AudioSegment
            audio = AudioSegment.from_mp3(mp3_path)
            
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                wav_path = tmp.name
            
            audio.export(wav_path, format="wav")
            
            with open(wav_path, "rb") as f:
                wav_data = f.read()
            
            os.unlink(wav_path)
            return wav_data
            
        except ImportError:
            # Try ffmpeg directly
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                wav_path = tmp.name
            
            process = await asyncio.create_subprocess_exec(
                "ffmpeg", "-y", "-i", mp3_path, wav_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await process.communicate()
            
            with open(wav_path, "rb") as f:
                wav_data = f.read()
            
            os.unlink(wav_path)
            return wav_data
    
    def _synthesize_pyttsx3(self, text: str) -> bytes:
        """Synthesize using pyttsx3"""
        import pyttsx3
        
        engine = pyttsx3.init()
        
        # Set voice properties
        voices = engine.getProperty('voices')
        # Try to find a female voice
        for voice in voices:
            if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                engine.setProperty('voice', voice.id)
                break
        
        engine.setProperty('rate', 150)  # Speed
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name
        
        engine.save_to_file(text, tmp_path)
        engine.runAndWait()
        
        with open(tmp_path, "rb") as f:
            audio_data = f.read()
        
        os.unlink(tmp_path)
        return audio_data
    
    def _generate_silence(self, duration: float) -> bytes:
        """Generate silent WAV audio"""
        num_samples = int(self.sample_rate * duration)
        
        # Create silent samples
        samples = [0] * num_samples
        
        # Create WAV file in memory
        import io
        buffer = io.BytesIO()
        
        with wave.open(buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(struct.pack(f'{num_samples}h', *samples))
        
        return buffer.getvalue()


class MultilingualTTS(TTSEngine):
    """Extended TTS with multilingual support"""
    
    VOICE_MAP = {
        "en": "en-GB-SoniaNeural",      # English - British female
        "hi": "hi-IN-SwaraNeural",       # Hindi female
        "ta": "ta-IN-PallaviNeural",     # Tamil female
        "te": "te-IN-ShrutiNeural",      # Telugu female
        "bn": "bn-IN-TanishaaNeural",    # Bengali female
        "gu": "gu-IN-DhwaniNeural",      # Gujarati female
        "mr": "mr-IN-AarohiNeural",      # Marathi female
    }
    
    def __init__(self):
        super().__init__()
        self.current_language = "en"
    
    async def synthesize(self, text: str, language: str = None) -> bytes:
        """Synthesize with language detection or specification"""
        lang = language or self._detect_language(text)
        voice = self.VOICE_MAP.get(lang, self.VOICE_MAP["en"])
        
        print(f"[TTS] Detected language: {lang}, Using voice: {voice}")
        
        if self._fallback == "edge_tts":
            import edge_tts
            
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                tmp_path = tmp.name
            
            try:
                # Same rate boost as main engine
                communicate = edge_tts.Communicate(text, voice, rate="+15%")
                await communicate.save(tmp_path)
                
                with open(tmp_path, "rb") as f:
                    audio_data = f.read()
                return audio_data
            finally:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
        else:
            return await super().synthesize(text, voice)
            
    def _detect_language(self, text: str) -> str:
        """Simple language detection based on script"""
        # Check for Devanagari script (Hindi, Marathi)
        if any('\u0900' <= char <= '\u097F' for char in text):
            return "hi"
        # Check for Tamil script
        if any('\u0B80' <= char <= '\u0BFF' for char in text):
            return "ta"
        # Default to English
        return "en"
