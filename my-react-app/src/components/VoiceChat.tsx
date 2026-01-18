// Advanced VoiceChat Component - Smooth Voice-to-Voice AI with Web Speech API
import { useState, useRef, useCallback, useEffect } from 'react';
import './VoiceChat.css';

interface Message {
  role: 'user' | 'assistant';
  text: string;
  timestamp: Date;
  toolUsed?: string;
}

interface VoiceChatProps {
  onAudioResponse: (audioData: ArrayBuffer, onComplete?: () => void) => void;
  onStatusChange: (status: 'idle' | 'listening' | 'thinking' | 'speaking') => void;
}

export default function VoiceChat({ onAudioResponse, onStatusChange }: VoiceChatProps) {
  const [status, setStatus] = useState<'idle' | 'listening' | 'thinking' | 'speaking' | 'connecting'>('connecting');
  const [messages, setMessages] = useState<Message[]>([]);
  const [transcript, setTranscript] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [vadEnabled, setVadEnabled] = useState(false);
  const vadEnabledRef = useRef(false);
  const [inputVal, setInputVal] = useState('');

  const wsRef = useRef<WebSocket | null>(null);
  const recognitionRef = useRef<any>(null); // For Web Speech API
  const chatEndRef = useRef<HTMLDivElement>(null);
  const transcriptRef = useRef('');

  // Sync ref
  useEffect(() => { vadEnabledRef.current = vadEnabled; }, [vadEnabled]);

  // Auto-scroll to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, transcript]);

  // Connect to WebSocket
  useEffect(() => {
    const connect = () => {
      const ws = new WebSocket('ws://localhost:8000/ws/voice');

      ws.onopen = () => {
        console.log('[VoiceChat] Connected to Lola');
        setStatus('idle');
        setError(null);
      };

      ws.onmessage = async (event) => {
        const data = JSON.parse(event.data);

        switch (data.type) {
          case 'status':
            // Don't override local listening status if we are using Web Speech
            if (data.status === 'listening' && recognitionRef.current) return;
            setStatus(data.status);
            onStatusChange(data.status);
            break;

          case 'transcript':
            setTranscript(data.text);
            break;

          case 'response':
            setMessages(prev => [...prev, {
              role: 'assistant',
              text: data.text,
              timestamp: new Date(),
              toolUsed: data.tool_used
            }]);
            break;

          case 'audio_response':
            try {
              if (data.audio && data.audio.length > 100) {
                const audioBytes = Uint8Array.from(atob(data.audio), c => c.charCodeAt(0));

                // Play audio and wait for completion
                onAudioResponse(audioBytes.buffer, () => {
                  console.log("[VoiceChat] Audio finished");
                  // Auto-resume listening if VAD is enabled
                  // We need to access the LATEST value of vadEnabled, so use ref or state in functional update?
                  // Easier: just check state. BUT state might be stale in callback closure?
                  // No, because we create this callback fresh if we are careful, or usage 'vadEnabled' from scope.
                  // BETTER: Use a ref for vadEnabled to access current value in callback
                  if (vadEnabledRef.current) {
                    console.log("[VoiceChat] Auto-resuming listening...");
                    startListening();
                  } else {
                    setStatus('idle');
                    onStatusChange('idle');
                  }
                });

              } else {
                throw new Error("Empty audio");
              }
            } catch (e) {
              if (data.text) speakWithBrowser(data.text);
            }
            break;

          case 'error':
            setError(data.message);
            setStatus('idle');
            break;
        }
      };

      ws.onclose = () => {
        console.log('[VoiceChat] Disconnected');
        setStatus('connecting');
        setTimeout(connect, 3000);
      };

      ws.onerror = () => {
        setError('Connection failed. Is the backend running?');
      };

      wsRef.current = ws;
    };

    connect();

    return () => {
      wsRef.current?.close();
      if (recognitionRef.current) recognitionRef.current.stop();
    };
  }, [onAudioResponse, onStatusChange]);

  // Browser TTS Fallback
  const speakWithBrowser = (text: string) => {
    const utterance = new SpeechSynthesisUtterance(text);
    const voices = window.speechSynthesis.getVoices();
    const femaleVoice = voices.find(v => v.name.includes('Female') || v.name.includes('Zira') || v.name.includes('Google US English'));
    if (femaleVoice) utterance.voice = femaleVoice;

    utterance.rate = 1.1;
    utterance.pitch = 1.1;

    utterance.onstart = () => {
      setStatus('speaking');
      onStatusChange('speaking');
    };
    utterance.onend = () => {
      setStatus('idle');
      onStatusChange('idle');
      if (vadEnabled) startListening(); // Resume listening if auto-mode
    };

    window.speechSynthesis.speak(utterance);
  };

  // Web Speech API for STT
  const startListening = useCallback(() => {
    if (!('webkitSpeechRecognition' in window)) {
      setError("Browser doesn't support Speech API. Use Chrome.");
      return;
    }

    if (recognitionRef.current) {
      try { recognitionRef.current.stop(); } catch (e) { }
    }

    const recognition = new (window as any).webkitSpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
      setStatus('listening');
      onStatusChange('listening');
      setTranscript('');
    };

    recognition.onresult = (event: any) => {
      const current = event.resultIndex;
      const transcriptText = event.results[current][0].transcript;
      setTranscript(transcriptText);
    };

    recognition.onspeechend = () => {
      recognition.stop();
      setTimeout(() => {
        if (transcriptRef.current.trim()) {
          handleSubmit(transcriptRef.current);
        } else if (vadEnabled) {
          startListening();
        } else {
          setStatus('idle');
          onStatusChange('idle');
        }
      }, 500);
    };

    recognition.onerror = (event: any) => {
      if (event.error === 'no-speech' && vadEnabled) {
        startListening();
        return;
      }
      setStatus('idle');
    };

    recognitionRef.current = recognition;
    recognition.start();
  }, [vadEnabled, onStatusChange]);

  useEffect(() => { transcriptRef.current = transcript; }, [transcript]);

  const handleSubmit = (text: string) => {
    if (!text.trim() || !wsRef.current) return;

    wsRef.current.send(JSON.stringify({
      type: 'text',
      text: text
    }));

    setMessages(prev => [...prev, {
      role: 'user',
      text: text,
      timestamp: new Date()
    }]);

    setTranscript('');
    setInputVal('');
    setStatus('thinking');
    onStatusChange('thinking');
  };

  const toggleVad = () => {
    if (vadEnabled) {
      setVadEnabled(false);
      if (recognitionRef.current) recognitionRef.current.stop();
      setStatus('idle');
    } else {
      setVadEnabled(true);
      startListening();
    }
  };

  // Status Helpers
  const statusLabels = {
    connecting: 'Connecting...',
    idle: 'Online',
    listening: 'Listening...',
    thinking: 'Thinking...',
    speaking: 'Speaking...'
  };

  const getGlowColor = () => {
    switch (status) {
      case 'listening': return 'glow-green';
      case 'thinking': return 'glow-purple';
      case 'speaking': return 'glow-pink';
      case 'connecting': return 'glow-orange';
      default: return 'glow-blue';
    }
  };

  return (
    <div className="voice-chat-container">
      {/* Dynamic Glow Background */}
      <div className={`ambient-glow ${getGlowColor()}`} />

      {/* Header & Status */}
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        position: 'relative',
        zIndex: 1
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <div className={`status-dot ${status === 'listening' ? 'pulse' : ''}`}
            style={{ background: error ? '#ef4444' : (status === 'idle' ? '#10b981' : (status === 'connecting' ? '#f59e0b' : '#3b82f6')) }} />
          <span style={{ fontSize: '13px', fontWeight: 600, color: 'rgba(255,255,255,0.9)', textTransform: 'uppercase', letterSpacing: '1px' }}>
            {error ? 'Error' : statusLabels[status]}
          </span>
        </div>
      </div>

      {error && (
        <div style={{
          fontSize: '11px',
          color: '#f87171',
          background: 'rgba(239, 68, 68, 0.1)',
          padding: '8px',
          borderRadius: '8px',
          marginTop: '4px'
        }}>
          {error}
        </div>
      )}

      {/* Chat History */}
      <div className="chat-area">
        {messages.length === 0 && (
          <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: '10px', color: 'rgba(255,255,255,0.4)' }}>
            <div style={{ fontSize: '40px' }}>👋</div>
            <div style={{ fontStyle: 'italic' }}>Say "Hi Lola" or ask about data plans...</div>
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i} className={msg.role === 'user' ? 'message-user' : 'message-assistant'}>
            {msg.text}
            {msg.toolUsed && (
              <div className="tool-badge">
                <span>⚡</span> {msg.toolUsed}
              </div>
            )}
          </div>
        ))}

        {transcript && status === 'listening' && (
          <div className="message-user" style={{ opacity: 0.7, fontStyle: 'italic' }}>
            {transcript}...
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      {/* Controls */}
      <div style={{ display: 'flex', gap: '10px', zIndex: 1 }}>
        <button
          onClick={toggleVad}
          className={`control-btn ${vadEnabled ? 'btn-stop' : 'btn-primary'}`}
        >
          {vadEnabled ? (
            <>⏹️ Stop Voice</>
          ) : (
            <>🎙️ Star Voice Chat</>
          )}
        </button>
      </div>

      {/* Text Input */}
      <div className="input-wrapper">
        <input
          type="text"
          className="chat-input"
          placeholder="Type a message..."
          value={inputVal}
          onChange={(e) => setInputVal(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') handleSubmit(inputVal);
          }}
        />
        <button
          className="send-btn"
          onClick={() => handleSubmit(inputVal)}
        >
          ➤
        </button>
      </div>
    </div>
  );
}
