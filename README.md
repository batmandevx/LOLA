# LOLA - Advanced Multilingual AI Avatar

Lola is a state-of-the-art interactive 3D AI agent designed for **Worktual** and **Vectone Mobile**. She features real-time voice interaction, multilingual capabilities (English, Hindi, Tamil), and a dynamic 3D avatar with precise lip-syncing.

![Lola Preview](https://via.placeholder.com/800x400?text=Lola+AI+Avatar+Preview)

## 🚀 Key Features

*   **Multilingual Voice Core**: Fluent in **English**, **Hindi**, and **Tamil**. Automatically switches languages and voices based on user input.
    *   *English*: `en-GB-SoniaNeural`
    *   *Hindi*: `hi-IN-SwaraNeural`
    *   *Tamil*: `ta-IN-PallaviNeural`
*   **Real-Time 3D Avatar**:
    *   Interactive 3D model powered by **Three.js**.
    *   **Advanced Lip-Sync**: Real-time audio analysis maps visemes to morph targets (`mouthOpen`, `viseme_aa`, etc.) for lifelike speech animation.
    *   Full-body animations (Idle, Talking, Gestures).
*   **Intelligent "Brain"**:
    *   Powered by **Llama 3.2 / Qwen 2.5** (via Ollama).
    *   **RAG-Lite Knowledge Base**: Injected with specific domain knowledge for **Worktual** (AI Contact Center, Lukas) and **Vectone Mobile** (Plans, Shortcodes like `*2357#`).
*   **High-Performance Audio**:
    *   **STT**: Faster Whisper 'small' model for accurate multilingual transcription.
    *   **TTS**: Optimized Edge TTS pipeline returning direct MP3 streams for low latency.

## 🛠️ Tech Stack

### Frontend
*   **React + TypeScript**: robust UI framework.
*   **Three.js / React-Three-Fiber**: 3D character rendering and scene management.
*   **Drei**: Utilities for environment, camera controls, and model loading.

### Backend
*   **Python (FastAPI)**: High-performance async server.
*   **WebSockets**: Real-time bidirectional communication for audio and text.
*   **Ollama**: Local LLM inference.
*   **Edge TTS**: High-quality neural speech synthesis.
*   **Whisper**: OpenAI's robust speech recognition model.

## 📦 Installation & Setup

### Prerequisites
*   Node.js & npm
*   Python 3.10+
*   [Ollama](https://ollama.com/) installed and running (`ollama serve`).

### 1. Backend Setup
```bash
cd backend
# Create virtual environment (optional but recommended)
python -m venv venv
.\venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Start the server
python server.py
```
*Server runs on `ws://localhost:8000/ws`*

### 2. Frontend Setup
```bash
cd my-react-app
npm install
npm run dev
```
*App runs on `http://localhost:5173`*

## 🧠 Fine-Tuning Integration
The project includes a fine-tuning dataset `lola_worktual_vectone_3000.jsonl` used to train the model on specific corporate knowledge. Key facts (locations, USSD codes, pricing) are also hard-coded into `knowledge_base.py` for immediate RAG retrieval.

## 📝 Usage
1.  Open the web interface.
2.  Click the microphone icon or speak to interact.
3.  **Try Multilingual**: Say "Namaste" or "Vanakkam" to switch languages instantly.
4.  **Ask Domain Questions**: "Check my Vectone balance" or "What does Worktual do?"

## 🤝 Contributing
1.  Fork the repository.
2.  Create your feature branch (`git checkout -b feature/AmazingFeature`).
3.  Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4.  Push to the branch (`git push origin feature/AmazingFeature`).
5.  Open a Pull Request.

---
Developed by **BatmanDevX**
