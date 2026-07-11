import os
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from dotenv import load_dotenv

from backend.live_handler import LiveSessionHandler

# Load environment variables
load_dotenv()

app = FastAPI(title="Katha Studio API")

# Mount the frontend directory to serve static files
# We'll point this to our frontend folder
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.get("/", response_class=HTMLResponse)
async def get_index():
    """Serve the main frontend HTML."""
    index_path = os.path.join(frontend_dir, "index.html")
    with open(index_path, "r", encoding="utf-8") as f:
        return f.read()

@app.websocket("/ws/story")
async def websocket_endpoint(websocket: WebSocket):
    """
    Main WebSocket endpoint for the conversational story loop.
    Handles incoming messages (text/voice) and streams back responses,
    image updates, and video events.
    """
    await websocket.accept()
    print("Client connected to /ws/story")
    
    try:
        # Initial greeting from the Narrator
        await websocket.send_json({
            "type": "story_text",
            "content": "Welcome to Katha Studio. What kind of story shall we tell today?"
        })
        
        # Initialize Story Engine per connection
        from backend.story_engine import StoryEngine
        from backend.image_generator import ImageGenerator
        from backend.tts_handler import TTSHandler
        from backend.video_generator import VideoGenerator
        
        engine = StoryEngine()
        image_gen = ImageGenerator()
        tts_gen = TTSHandler()
        video_gen = VideoGenerator()
        
        last_images = []
        
        while True:
            # Wait for user input
            data = await websocket.receive_json()
            message_type = data.get("type")
            
            if message_type == "user_input":
                user_text = data.get("content", "")
                print(f"Received user input: {user_text}")
                
                # Phase 2 - Story Engine processing
                response = engine.process_user_input(user_text)
                
                if engine.state.is_offline_mode:
                    await websocket.send_json({
                        "type": "agent_pushback",
                        "agentName": "System",
                        "message": "Cloud connection failed. Falling back to local offline model (Gemma 4). Responses may be slower."
                    })
                    
                if response["type"] == "pushback":
                    await websocket.send_json({
                        "type": "agent_pushback",
                        "agentName": "Narrator Agent",
                        "message": response["text"]
                    })
                    # Also append the pushback to the main story history
                    await websocket.send_json({
                        "type": "story_text",
                        "content": response["text"]
                    })
                    # Also generate audio for pushback
                    audio = tts_gen.generate_audio(response["text"])
                    if audio:
                        await websocket.send_json({
                            "type": "story_audio",
                            "audio_data": audio
                        })
                else:
                    await websocket.send_json({
                        "type": "story_text",
                        "content": response["text"]
                    })
                    
                    # Generate audio for story text
                    audio = tts_gen.generate_audio(response["text"])
                    if audio:
                        await websocket.send_json({
                            "type": "story_audio",
                            "audio_data": audio
                        })
                    
                    # Phase 3 - Pass scene_prompts to NB2 Lite
                    prompts = response.get('scene_prompts', [])
                    if prompts:
                        print(f"Generating images for prompts: {prompts}")
                        images = image_gen.generate_scenes(prompts)
                        if images:
                            last_images = images
                            await websocket.send_json({
                                "type": "scene_images",
                                "images": images
                            })
                
            elif message_type == "generate_video":
                print("Received video generation request")
                # We use the current scene context to generate a video
                context = engine.state.get_context_summary()
                prompt = f"Cinematic video based on this scene: {context}"
                
                # Run the blocking video generator in a separate thread so it doesn't freeze the websocket
                video_url = await asyncio.to_thread(video_gen.generate_video, prompt, last_images)
                
                await websocket.send_json({
                    "type": "video_ready",
                    "url": video_url
                })
                
    except WebSocketDisconnect:
        print("Client disconnected from /ws/story")

@app.websocket("/ws/live")
async def websocket_live_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for Gemini Live bidirectional audio streaming.
    """
    live_handler = LiveSessionHandler()
    await live_handler.handle_connection(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
