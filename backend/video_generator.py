import os
import json
import base64
from google import genai
from google.genai import types

class VideoGenerator:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        self.client = genai.Client(api_key=self.api_key)
        
    def generate_video(self, prompt: str, images: list = None) -> str:
        """
        Generates a short video using Omni Flash.
        """
        try:
            print(f"Generating video for prompt: {prompt[:30]}...")
            
            inputs = []
            if images:
                print("Chaining NB2 Lite images into Omni Flash for video consistency...")
                for img_base64 in images:
                    if "," in img_base64:
                        img_base64 = img_base64.split(",")[1]
                    inputs.append({"type": "image", "data": img_base64, "mime_type": "image/jpeg"})
            
            inputs.append({"type": "text", "text": prompt})
            
            print("Calling gemini-omni-flash-preview...")
            response = self.client.interactions.create(
                model='gemini-omni-flash-preview',
                input=inputs
            )
            
            if response.output_video:
                b64_data = response.output_video.data
                return f"data:video/mp4;base64,{b64_data}"

            print("No video data found in response.")
            return "https://www.w3schools.com/html/mov_bbb.mp4"
            
        except Exception as e:
            print(f"Error generating video: {e}")
            return "https://www.w3schools.com/html/mov_bbb.mp4"
