document.addEventListener('DOMContentLoaded', () => {
    // --- DOM Elements ---
    const statusIndicator = document.getElementById('connection-status');
    const pulse = document.querySelector('.pulse');
    const storyHistory = document.getElementById('story-history');
    const textInput = document.getElementById('text-input');
    const btnSend = document.getElementById('btn-send');
    const btnVoice = document.getElementById('btn-voice');
    const visualCanvas = document.getElementById('visual-canvas');
    const btnAnimate = document.getElementById('btn-animate');
    const agentToast = document.getElementById('agent-toast');
    const toastMessage = document.getElementById('toast-message');
    const btnLive = document.getElementById('btn-live');

    // --- WebSocket Connection ---
    let ws;
    
    function connectWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/story`;
        
        ws = new WebSocket(wsUrl);
        
        ws.onopen = () => {
            statusIndicator.textContent = 'Connected';
            statusIndicator.style.color = '#10B981'; // Emerald 500
            pulse.style.backgroundColor = '#10B981';
            pulse.style.boxShadow = '0 0 8px rgba(16, 185, 129, 0.5)';
        };
        
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            handleIncomingMessage(data);
        };
        
        ws.onclose = () => {
            statusIndicator.textContent = 'Disconnected. Reconnecting...';
            statusIndicator.style.color = '#EF4444'; // Red 500
            pulse.style.backgroundColor = '#EF4444';
            pulse.style.boxShadow = '0 0 8px rgba(239, 68, 68, 0.5)';
            setTimeout(connectWebSocket, 3000);
        };
    }

    // --- Message Handling ---
    function handleIncomingMessage(data) {
        switch(data.type) {
            case 'story_text':
                appendStoryText(data.content);
                break;
            case 'scene_images':
                updateCanvas(data.images);
                break;
            case 'agent_pushback':
                showAgentToast(data.message, data.agentName);
                break;
            case 'video_ready':
                playVideo(data.url);
                break;
            case 'story_audio':
                playAudio(data.audio_data);
                break;
        }
    }

    function playAudio(dataUri) {
        if (!dataUri) return;
        const audio = new Audio(dataUri);
        audio.play().catch(e => console.error("Error playing audio:", e));
    }

    function appendStoryText(text, isUser = false) {
        const p = document.createElement('p');
        p.className = isUser ? 'user-block' : 'story-block';
        
        if (isUser) {
            p.textContent = `"${text}"`;
            storyHistory.appendChild(p);
            scrollToBottom();
        } else {
            // Typewriter effect for story text
            storyHistory.appendChild(p);
            let i = 0;
            const speed = 30; // ms per char
            
            function typeWriter() {
                if (i < text.length) {
                    p.innerHTML += text.charAt(i);
                    i++;
                    scrollToBottom();
                    setTimeout(typeWriter, speed);
                }
            }
            typeWriter();
        }
    }

    function updateCanvas(images) {
        visualCanvas.innerHTML = ''; // Clear canvas
        if (images && images.length > 0) {
            btnAnimate.disabled = false;
            images.forEach(imgUrl => {
                const img = document.createElement('img');
                img.src = imgUrl;
                img.className = 'scene-image';
                visualCanvas.appendChild(img);
            });
        }
    }

    function showAgentToast(message, agentName = "Narrator Agent") {
        toastMessage.textContent = message;
        // Dynamically update the strong tag
        const toastStrong = agentToast.querySelector('strong');
        if (toastStrong) toastStrong.textContent = agentName;
        
        agentToast.classList.remove('hidden');
        
        // Hide after 5 seconds
        setTimeout(() => {
            agentToast.classList.add('hidden');
        }, 5000);
    }

    function playVideo(url) {
        visualCanvas.innerHTML = '';
        const video = document.createElement('video');
        video.src = url;
        video.autoplay = true;
        video.loop = true;
        video.controls = true;
        video.style.width = '100%';
        video.style.gridColumn = '1 / -1';
        video.style.borderRadius = '8px';
        visualCanvas.appendChild(video);
        
        // Reset animate button
        btnAnimate.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M8 5V19L19 12L8 5Z" fill="currentColor"/></svg> Animate`;
        btnAnimate.disabled = false;
    }

    function scrollToBottom() {
        const storySection = document.querySelector('.story-section');
        storySection.scrollTop = storySection.scrollHeight;
    }

    // --- Event Listeners ---
    
    function sendMessage(textOverride = null) {
        const text = textOverride || textInput.value.trim();
        if (text && ws && ws.readyState === WebSocket.OPEN) {
            // Show user message in UI
            appendStoryText(text, true);
            
            // Send to backend
            ws.send(JSON.stringify({
                type: 'user_input',
                content: text
            }));
            
            textInput.value = '';
        }
    }

    btnSend.addEventListener('click', () => sendMessage());
    
    textInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
    });

    btnAnimate.addEventListener('click', () => {
        if (ws && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({
                type: 'generate_video'
            }));
            btnAnimate.disabled = true;
            btnAnimate.innerHTML = 'Creating...';
        }
    });

    // --- Voice Recording (Browser SpeechRecognition Fallback) ---
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    let recognition = null;
    let isRecording = false;

    if (SpeechRecognition) {
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        // Default to English, but could be dynamic based on lang button
        recognition.lang = 'en-US'; 

        recognition.onstart = function() {
            isRecording = true;
            btnVoice.classList.add('recording');
            textInput.placeholder = "Listening...";
        };

        recognition.onresult = function(event) {
            const transcript = event.results[0][0].transcript;
            sendMessage(transcript);
        };

        recognition.onerror = function(event) {
            console.error("Speech recognition error", event.error);
            stopRecording();
        };

        recognition.onend = function() {
            stopRecording();
        };
    } else {
        console.warn("SpeechRecognition not supported in this browser.");
    }

    function stopRecording() {
        isRecording = false;
        btnVoice.classList.remove('recording');
        textInput.placeholder = "Talk to the story director... (or type here)";
    }

    btnVoice.addEventListener('click', () => {
        if (!recognition) {
            alert("Speech recognition is not supported in your browser.");
            return;
        }
        
        if (isRecording) {
            recognition.stop();
        } else {
            recognition.start();
        }
    });

    // --- Gemini Live Session ---
    let liveWs = null;
    let audioContext = null;
    let microphone = null;
    let processor = null;
    let isLive = false;

    // --- Live Audio Playback ---
    let livePlaybackContext = null;
    let nextStartTime = 0;

    function playPcmChunk(base64Data, sampleRate = 24000) {
        if (!livePlaybackContext) {
            livePlaybackContext = new (window.AudioContext || window.webkitAudioContext)({ sampleRate });
        }
        
        const binaryString = atob(base64Data);
        const bytes = new Uint8Array(binaryString.length);
        for (let i = 0; i < binaryString.length; i++) {
            bytes[i] = binaryString.charCodeAt(i);
        }
        
        // Convert to Float32
        const int16Array = new Int16Array(bytes.buffer);
        const float32Array = new Float32Array(int16Array.length);
        for (let i = 0; i < int16Array.length; i++) {
            float32Array[i] = int16Array[i] / 32768.0;
        }
        
        const buffer = livePlaybackContext.createBuffer(1, float32Array.length, sampleRate);
        buffer.getChannelData(0).set(float32Array);
        
        const source = livePlaybackContext.createBufferSource();
        source.buffer = buffer;
        source.connect(livePlaybackContext.destination);
        
        // Schedule playback to be continuous
        const currentTime = livePlaybackContext.currentTime;
        if (nextStartTime < currentTime) {
            nextStartTime = currentTime;
        }
        source.start(nextStartTime);
        nextStartTime += buffer.duration;
    }

    async function startLiveSession() {
        try {
            // Request microphone access
            const stream = await navigator.mediaDevices.getUserMedia({ audio: {
                sampleRate: 16000,
                channelCount: 1,
                echoCancellation: true
            } });
            
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            const wsUrl = `${protocol}//${window.location.host}/ws/live`;
            liveWs = new WebSocket(wsUrl);

            liveWs.onopen = () => {
                isLive = true;
                btnLive.style.background = '#EF4444';
                btnLive.style.color = 'white';
                btnLive.textContent = '⏹️ End Live';
                statusIndicator.textContent = 'Live Session Active';

                // Set up audio processing to send to backend
                audioContext = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 16000 });
                microphone = audioContext.createMediaStreamSource(stream);
                processor = audioContext.createScriptProcessor(4096, 1, 1);

                processor.onaudioprocess = function(e) {
                    if (liveWs && liveWs.readyState === WebSocket.OPEN) {
                        const inputData = e.inputBuffer.getChannelData(0);
                        // Convert float32 to int16 PCM
                        const pcmData = new Int16Array(inputData.length);
                        for (let i = 0; i < inputData.length; i++) {
                            const s = Math.max(-1, Math.min(1, inputData[i]));
                            pcmData[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
                        }
                        // Base64 encode and send
                        const base64Data = btoa(String.fromCharCode.apply(null, new Uint8Array(pcmData.buffer)));
                        liveWs.send(base64Data);
                    }
                };

                microphone.connect(processor);
                processor.connect(audioContext.destination);
            };

            liveWs.onmessage = (event) => {
                const data = JSON.parse(event.data);
                if (data.type === 'audio_chunk') {
                    // Gemini Live API returns raw 24kHz PCM
                    playPcmChunk(data.data, 24000);
                } else if (data.type === 'text_chunk') {
                    // Append text progressively
                    console.log("Live Text:", data.text);
                }
            };

            liveWs.onclose = () => {
                stopLiveSession();
            };

        } catch (err) {
            console.error("Error starting live session:", err);
            alert("Could not access microphone or connect to Live session.");
        }
    }

    function stopLiveSession() {
        if (liveWs) {
            liveWs.close();
            liveWs = null;
        }
        if (processor) {
            processor.disconnect();
            processor = null;
        }
        if (microphone) {
            microphone.disconnect();
            microphone = null;
        }
        if (audioContext) {
            audioContext.close();
            audioContext = null;
        }
        if (livePlaybackContext) {
            livePlaybackContext.close();
            livePlaybackContext = null;
        }
        nextStartTime = 0;
        
        isLive = false;
        btnLive.style.background = 'rgba(239, 68, 68, 0.2)';
        btnLive.style.color = '#EF4444';
        btnLive.textContent = '🎙️ Go Live';
        statusIndicator.textContent = 'Connected';
    }

    btnLive.addEventListener('click', () => {
        if (isLive) {
            stopLiveSession();
        } else {
            startLiveSession();
        }
    });

    // Initialize
    connectWebSocket();
});
