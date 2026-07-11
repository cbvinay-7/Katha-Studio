import os
import base64
from google import genai
from google.genai import types

class TTSHandler:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        self.client = genai.Client(api_key=self.api_key)
        
    def generate_audio(self, text: str) -> str:
        """
        Generates TTS audio using Gemini 3.1 Flash TTS.
        Returns a base64 data URI of the audio.
        """
        try:
            print(f"Generating audio for text: {text[:30]}...")
            # Note: At the time of this implementation, the exact method for TTS in the new SDK
            # might be a standard generate_content call with a specific model and config,
            # or a dedicated generate_audio method. We will use generate_content as a safe default
            # if generate_audio is not explicitly available, assuming the model returns audio bytes.
            # But according to docs, we should use the specific TTS model.
            
            # Using generate_content and requesting audio output via SpeechConfig
            response = self.client.models.generate_content(
                model='gemini-3.1-flash-tts-preview',
                contents=text,
                config=types.GenerateContentConfig(
                    speech_config=types.SpeechConfig(
                        voice_config=types.VoiceConfig(
                            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                                voice_name='Puck'
                            )
                        )
                    )
                )
            )
            
            # The response should contain inline_data with the audio
            # Let's extract it
            if response.candidates and response.candidates[0].content.parts:
                for part in response.candidates[0].content.parts:
                    if part.inline_data:
                        audio_bytes = part.inline_data.data
                        mime_type = part.inline_data.mime_type or "audio/mp3"
                        if "audio/l16" in mime_type or "audio/pcm" in mime_type:
                            import wave, io
                            f = io.BytesIO()
                            w = wave.open(f, 'wb')
                            w.setnchannels(1)
                            w.setsampwidth(2)
                            w.setframerate(24000)
                            w.writeframes(audio_bytes)
                            w.close()
                            audio_bytes = f.getvalue()
                            mime_type = "audio/wav"
                            
                        base64_audio = base64.b64encode(audio_bytes).decode('utf-8')
                        return f"data:{mime_type};base64,{base64_audio}"
            
            # Fallback if no audio data found
            return None
        except Exception as e:
            print(f"Error generating audio: {e}")
            return None
