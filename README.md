# Katha Studio 🎬✨

**Katha Studio** is an interactive, real-time conversational film director built for the **Google DeepMind Bangalore Hackathon**. It orchestrates cloud AI and local models to create a resilient, high-velocity creative pipeline.

## 🏆 Hackathon Tracks Targeted

### 1. Special Prize: Local-First Agents on Gemma
**The Problem:** Cloud-based creative agents die completely when the internet connection drops, breaking the creative flow and violating strict data privacy requirements.
**Our Solution:** Katha Studio implements a resilient **Offline Narrator Agent**. If the cloud connection fails (or API keys are invalid), the system automatically catches the error, maintains the story state, and seamlessly shifts the entire workload to a local **Gemma 4 (e2b)** model running via Ollama. It continues the "sense-decide-act" loop entirely on-device.

### 2. Problem Statement 3: High-Throughput Creative Workflows (NB2 Lite)
**The Problem:** Traditional storyboard generation is slow and not load-bearing to the creative process.
**Our Solution:** We use **Nano Banana 2 Lite** programmatically. As the user talks to the Director Agent, the system instantly generates high-fidelity 1K resolution scene compositions in the background. This real-time visual generation is load-bearing—the user relies on these instant visuals to make their next creative decision.

### 3. Problem Statement 4: Conversational Video (Omni Flash)
**The Solution:** We chain the ultra-fast images from NB2 Lite into an animation pipeline. The user can generate a cinematic video of the scene using **Omni Flash**, creating a seamless multi-shot narrative timeline.

## 🚀 Features
- **"AI Has Taste" Director Agent:** The agent isn't a yes-man; it pushes back on bad narrative choices to maintain cinematic tension.
- **Glassmorphism Mobile UI:** A premium, responsive web interface that feels like a native mobile app.
- **Real-time WebSocket Architecture:** Bidirectional streaming for instantaneous feedback.
- **Seamless Local Fallback:** Auto-routes to `gemma4:e2b` on connection failure.

## 🛠️ Tech Stack
- **Backend:** Python, FastAPI, WebSockets
- **Frontend:** HTML5, CSS3 (Glassmorphism), Vanilla JS
- **AI Models:** Gemini 3.5 Flash, Nano Banana 2 Lite, Omni Flash, Gemma 4 (Local/Ollama)

## 🏃‍♂️ How to Run

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Setup Local Gemma (For Offline Fallback):**
   ```bash
   ollama run gemma4:e2b
   ```

3. **Configure Environment:**
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_actual_key_here
   # Set to INVALID_KEY_FOR_TESTING to test the local offline fallback!
   ```

4. **Start the Server:**
   ```bash
   python -m backend.main
   ```

5. **Access the App:**
   Open `http://localhost:8000` in your browser.

---
*Built with ❤️ at the Google DeepMind Bangalore Hackathon*
