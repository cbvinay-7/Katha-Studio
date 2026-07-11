import os
import asyncio
import base64
from fastapi import WebSocket, WebSocketDisconnect
from google import genai
from google.genai import types

class LiveSessionHandler:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        self.client = genai.Client(api_key=self.api_key)

    async def handle_connection(self, websocket: WebSocket):
        await websocket.accept()
        print("Client connected to /ws/live")

        try:
            # Connect to Gemini Live
            # Note: We need a generation config with speech config to ensure audio output
            config = types.LiveConnectConfig(
                response_modalities=['AUDIO'],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name='Puck'
                        )
                    )
                )
            )
            
            # Use gemini-3.1-flash-live-preview
            async with self.client.aio.live.connect(model='gemini-3.1-flash-live-preview', config=config) as session:
                print("Connected to Gemini Live!")
                
                # Task to receive audio from frontend and send to Gemini
                async def receive_from_frontend():
                    try:
                        while True:
                            message = await websocket.receive_text()
                            # We expect base64 encoded audio chunks from the frontend
                            audio_bytes = base64.b64decode(message)
                            await session.send_realtime_input(media={"mime_type": "audio/pcm;rate=16000", "data": audio_bytes})
                    except WebSocketDisconnect:
                        print("Frontend disconnected.")
                    except Exception as e:
                        print(f"Error receiving from frontend: {e}")

                # Task to receive responses from Gemini and send to frontend
                async def receive_from_gemini():
                    try:
                        async for response in session.receive():
                            server_content = response.server_content
                            if server_content and server_content.model_turn:
                                for part in server_content.model_turn.parts:
                                    if part.inline_data:
                                        # It's an audio chunk
                                        audio_data = part.inline_data.data
                                        b64_audio = base64.b64encode(audio_data).decode('utf-8')
                                        await websocket.send_json({
                                            "type": "audio_chunk",
                                            "data": b64_audio,
                                            "mime_type": part.inline_data.mime_type
                                        })
                                    elif part.text:
                                        # It's text
                                        await websocket.send_json({
                                            "type": "text_chunk",
                                            "text": part.text
                                        })
                    except Exception as e:
                        print(f"Error receiving from Gemini: {e}")

                # Run both tasks concurrently
                await asyncio.gather(
                    receive_from_frontend(),
                    receive_from_gemini()
                )

        except Exception as e:
            print(f"Error connecting to Gemini Live: {e}")
        finally:
            print("Live session closed.")
            try:
                await websocket.close()
            except:
                pass
