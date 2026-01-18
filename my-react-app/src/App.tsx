// Lola - Voice AI Agent with 3D Avatar
import { useEffect, useRef, useState, useCallback } from "react";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import VoiceChat from "./components/VoiceChat";

type LolaStatus = 'idle' | 'listening' | 'thinking' | 'speaking';

export default function App() {
  const mountRef = useRef<HTMLDivElement | null>(null);
  const rendererRef = useRef<THREE.WebGLRenderer | null>(null);
  const mixerRef = useRef<THREE.AnimationMixer | null>(null);
  const actionRef = useRef<THREE.AnimationAction | null>(null);
  const soundRef = useRef<THREE.Audio | null>(null);
  const listenerRef = useRef<THREE.AudioListener | null>(null);
  const analyserRef = useRef<THREE.AudioAnalyser | null>(null);
  const modelRef = useRef<THREE.Group | null>(null);

  const [progress, setProgress] = useState(0);
  const [ready, setReady] = useState(false);
  const [lolaStatus, setLolaStatus] = useState<LolaStatus>('idle');

  // Handle audio response from backend - trigger lipsync
  const handleAudioResponse = useCallback(async (audioData: ArrayBuffer, onComplete?: () => void) => {
    if (!soundRef.current || !listenerRef.current || !actionRef.current) return;

    try {
      if (listenerRef.current.context.state === 'suspended') {
        await listenerRef.current.context.resume();
      }

      const audioContext = listenerRef.current.context as AudioContext;
      const audioBuffer = await audioContext.decodeAudioData(audioData.slice(0));

      if (soundRef.current.isPlaying) {
        soundRef.current.stop();
      }

      soundRef.current.setBuffer(audioBuffer);

      // Setup onEnded callback
      if (onComplete) {
        soundRef.current.onEnded = onComplete;
      }

      if (actionRef.current) {
        actionRef.current.fadeOut(0.2); // Fade out idle/other animation to let capabilities take over? 
        // Actually, we might want to blend, but for now let's just play audio
      }

      soundRef.current.play();

    } catch (err) {
      console.error("[Lola] Error playing audio:", err);
      if (onComplete) onComplete(); // Fallback so we don't hang
    }
  }, []);

  // Handle status changes
  const handleStatusChange = useCallback((status: LolaStatus) => {
    setLolaStatus(status);
  }, []);

  useEffect(() => {
    if (mountRef.current) mountRef.current.innerHTML = "";

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0a0a0f);

    const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.1, 1000);

    const renderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: true,
      preserveDrawingBuffer: true
    });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.2;
    mountRef.current?.appendChild(renderer.domElement);
    rendererRef.current = renderer;

    scene.add(new THREE.AmbientLight(0xffffff, 0.8));

    const keyLight = new THREE.DirectionalLight(0xffffff, 1.5);
    keyLight.position.set(2, 5, 10);
    scene.add(keyLight);

    const fillLight = new THREE.DirectionalLight(0x8888ff, 0.5);
    fillLight.position.set(-5, 2, 5);
    scene.add(fillLight);

    const rimLight = new THREE.DirectionalLight(0xffffff, 0.3);
    rimLight.position.set(0, 3, -10);
    scene.add(rimLight);

    const listener = new THREE.AudioListener();
    camera.add(listener);
    listenerRef.current = listener;
    const sound = new THREE.Audio(listener);
    soundRef.current = sound;
    analyserRef.current = new THREE.AudioAnalyser(sound, 32);

    const loader = new GLTFLoader();
    const modelPath = `/model.glb?v=${new Date().getTime()}`;

    loader.load(
      modelPath,
      (gltf) => {
        const model = gltf.scene;
        modelRef.current = model;
        scene.add(model);

        const box = new THREE.Box3().setFromObject(model);
        const size = box.getSize(new THREE.Vector3());
        const center = box.getCenter(new THREE.Vector3());
        model.position.x -= center.x;
        model.position.z -= center.z;
        model.position.y -= box.min.y;

        const faceY = size.y * 0.6;
        camera.position.set(0, faceY, size.z * 3.5);
        camera.lookAt(0, faceY, 0);

        if (gltf.animations.length > 0) {
          const mixer = new THREE.AnimationMixer(model);
          mixerRef.current = mixer;
          const action = mixer.clipAction(gltf.animations[0]);
          action.play(); // Play idle animation
          actionRef.current = action;
        }
        setReady(true);
      },
      (xhr) => {
        if (xhr.lengthComputable) {
          setProgress(Math.round((xhr.loaded / xhr.total) * 100));
        }
      },
      (err) => console.error("Model Load Error:", err)
    );

    const clock = new THREE.Clock();
    let frameId: number;

    const animate = () => {
      frameId = requestAnimationFrame(animate);
      if (mixerRef.current) mixerRef.current.update(clock.getDelta());

      // Lipsync logic - TARGET SPECIFIC VISEMES
      if (soundRef.current?.isPlaying && analyserRef.current && modelRef.current) {
        const data = analyserRef.current.getFrequencyData();
        // Calculate average volume from lower frequencies (vowels)
        let sum = 0;
        for (let i = 0; i < 10; i++) sum += data[i];
        const volume = Math.min((sum / 10) / 255, 1.0); // Normalize 0-1

        modelRef.current.traverse((child) => {
          if ((child as THREE.Mesh).isMesh && (child as THREE.Mesh).morphTargetInfluences && (child as THREE.Mesh).morphTargetDictionary) {
            const mesh = child as THREE.Mesh;
            const dict = mesh.morphTargetDictionary!;

            // Lipsync logic - Robust fuzzy matching for diverse models

            // Find any target that looks like a mouth opening
            // Priorities: exact matches -> known visemes -> general 'open' -> jaw
            let targetIndex = -1;

            const candidates = [
              'mouthOpen', 'mouth_open', 'jawOpen', 'jaw_open', 'viseme_aa', 'viseme_aa',
              'v_aa', 'A01_Mouth_Open', 'MouthOpen', 'JawOpen'
            ];

            for (const name of candidates) {
              if (dict[name] !== undefined) {
                targetIndex = dict[name];
                break;
              }
            }

            // Fallback: search keys for "mouth" and "open"
            if (targetIndex === -1) {
              const keys = Object.keys(dict);
              const match = keys.find(k => k.toLowerCase().includes('mouth') && k.toLowerCase().includes('open'));
              if (match) targetIndex = dict[match];
            }

            if (targetIndex !== -1) {
              const current = mesh.morphTargetInfluences![targetIndex];
              // Increased sensitivity (x4.0) for better visibility
              const target = Math.max(0, (volume * 4.0) - 0.05);
              mesh.morphTargetInfluences![targetIndex] = THREE.MathUtils.lerp(current, target, 0.5);
            }
          }
        });
      }
      renderer.render(scene, camera);
    };
    animate();

    // Handle resize
    const handleResize = () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    };
    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      cancelAnimationFrame(frameId);
      setReady(false);
      if (rendererRef.current) {
        rendererRef.current.dispose();
        rendererRef.current.forceContextLoss();
      }
      scene.traverse((object) => {
        if (object instanceof THREE.Mesh) {
          object.geometry.dispose();
          if (Array.isArray(object.material)) {
            object.material.forEach(m => m.dispose());
          } else {
            object.material.dispose();
          }
        }
      });
      if (mountRef.current) mountRef.current.innerHTML = "";
    };
  }, []);

  // Status indicator colors
  const statusGlow = {
    idle: 'rgba(16, 185, 129, 0.3)',
    listening: 'rgba(59, 130, 246, 0.5)',
    thinking: 'rgba(139, 92, 246, 0.5)',
    speaking: 'rgba(236, 72, 153, 0.5)'
  };

  return (
    <div style={{
      width: "100vw",
      height: "100vh",
      position: "relative",
      background: "linear-gradient(180deg, #0a0a0f 0%, #1a1a2e 100%)",
      overflow: "hidden"
    }}>
      {/* 3D Avatar Canvas */}
      <div
        ref={mountRef}
        style={{
          width: "100%",
          height: "100%",
          filter: lolaStatus === 'speaking' ? 'brightness(1.1)' : 'brightness(1)'
        }}
      />

      {/* Header */}
      <div style={{
        position: "fixed",
        top: "20px",
        left: "50%",
        transform: "translateX(-50%)",
        textAlign: "center",
        zIndex: 10
      }}>
        <h1 style={{
          margin: 0,
          fontSize: "28px",
          fontWeight: 700,
          color: "white",
          textShadow: "0 2px 20px rgba(139, 92, 246, 0.5)",
          letterSpacing: "2px"
        }}>
          LOLA
        </h1>
        <p style={{
          margin: "4px 0 0 0",
          fontSize: "12px",
          color: "rgba(255,255,255,0.6)",
          letterSpacing: "4px",
          textTransform: "uppercase"
        }}>
          AI Voice Assistant
        </p>
      </div>

      {/* Loading Screen */}
      {!ready && (
        <div style={{
          position: "fixed",
          inset: 0,
          background: "rgba(10, 10, 15, 0.95)",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          zIndex: 100
        }}>
          <div style={{
            width: "200px",
            marginBottom: "20px"
          }}>
            <p style={{ color: "#fff", textAlign: "center", marginBottom: "10px" }}>
              Loading Lola... {progress}%
            </p>
            <div style={{
              width: "100%",
              height: "4px",
              background: "#333",
              borderRadius: "2px",
              overflow: "hidden"
            }}>
              <div style={{
                width: `${progress}%`,
                height: "100%",
                background: "linear-gradient(90deg, #3b82f6, #8b5cf6)",
                borderRadius: "2px",
                transition: "width 0.3s ease"
              }} />
            </div>
          </div>
        </div>
      )}

      {/* Voice Chat Interface */}
      {ready && (
        <div style={{
          position: "fixed",
          bottom: "40px",
          right: "40px",
          zIndex: 10
        }}>
          <VoiceChat
            onAudioResponse={handleAudioResponse}
            onStatusChange={handleStatusChange}
          />
        </div>
      )}

      {/* Powered By Footer */}
      <div style={{
        position: "fixed",
        bottom: "10px",
        right: "20px",
        fontSize: "11px",
        color: "rgba(255,255,255,0.3)",
        zIndex: 5
      }}>
        Powered by Worktual AI
      </div>
    </div>
  );
}