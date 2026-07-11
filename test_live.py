import asyncio
import os
import traceback
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

async def main():
    try:
        client = genai.Client()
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
        async with client.aio.live.connect(model='gemini-3.1-flash-live-preview', config=config) as s:
            print('Connected to gemini-3.1-flash-live-preview with config!')
    except Exception as e:
        print("Failed to connect to 3.1 with config!")
        traceback.print_exc()

    try:
        client = genai.Client()
        async with client.aio.live.connect(model='gemini-3.1-flash-live-preview') as s:
            print('Connected to gemini-3.1-flash-live-preview WITHOUT config!')
    except Exception as e:
        print("Failed to connect to 3.1 WITHOUT config!")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
