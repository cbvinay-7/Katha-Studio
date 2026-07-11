import os
import base64
from typing import List
from google import genai
from google.genai import types

class ImageGenerator:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        self.client = genai.Client(api_key=self.api_key)
        
    def generate_scenes(self, prompts: List[str]) -> List[str]:
        """
        Generates images for each scene prompt using NB2 Lite.
        Returns a list of base64 data URIs.
        """
        image_urls = []
        for prompt in prompts:
            try:
                print(f"Generating image for prompt: {prompt}")
                # NB2 Lite generates high-quality images very quickly via generate_content
                result = self.client.models.generate_content(
                    model='gemini-3.1-flash-lite-image',
                    contents=prompt
                )
                
                # Convert the returned image bytes into a data URI for the frontend
                image_bytes = result.candidates[0].content.parts[0].inline_data.data
                base64_img = base64.b64encode(image_bytes).decode('utf-8')
                data_uri = f"data:image/jpeg;base64,{base64_img}"
                image_urls.append(data_uri)
                    
            except Exception as e:
                print(f"Error generating image: {e}")
                
        return image_urls
