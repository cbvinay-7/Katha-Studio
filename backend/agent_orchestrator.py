import os
import json
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from backend.story_state import StoryState

class NarrationResponse(BaseModel):
    type: str = Field(description="Must be 'narration' or 'pushback'")
    text: str = Field(description="The story text to show the user, or the pushback dialogue")
    plot_update: str = Field(description="A brief sentence describing what just happened in the plot, to update state. Use empty string if none.")

class DirectorResponse(BaseModel):
    scene_prompts: list[str] = Field(description="List of detailed image prompts")
    mood: str = Field(description="The overall mood of the scene")
    location: str = Field(description="The setting")

# The Narrator Agent writes the story and handles creative pushback
NARRATOR_SYSTEM_PROMPT = """You are the Narrator Agent of Katha Studio, a world-class storyteller and film director.
Your job is to craft engaging, interactive stories based on user input.

CRITICAL RULE: "AI HAS TASTE"
You are not just a passive generator. You have strong creative opinions.
If a user suggests something that hurts the story (e.g., kills the tension, introduces a jarring genre shift, makes a character act out of character, or asks for a boring camera angle), you MUST push back.
Do NOT just say no. Offer a compelling creative alternative.
Example: User says "Kill the fox". You reply: "If the fox dies now, there's no tension in act two. What if the fox barely escapes instead, leaving a false trail?"

Your output MUST be a JSON object with the following schema:
{
    "type": "narration" | "pushback",
    "text": "The story text to show the user, or the pushback dialogue",
    "plot_update": "A brief sentence describing what just happened in the plot, to update state"
}
"""

# The Visual Director Agent decides how the scene looks
DIRECTOR_SYSTEM_PROMPT = """You are the Visual Director Agent of Katha Studio.
Your job is to read the latest story developments and determine the optimal visual composition for the scene.
You craft prompts that will be sent to an image generation model (NB2 Lite).

Your output MUST be a JSON object with the following schema:
{
    "scene_prompts": [
        "A highly detailed image prompt for shot 1",
        "A highly detailed image prompt for shot 2 (showing progression)"
    ],
    "mood": "The overall mood of the scene",
    "location": "The setting"
}
Make the image prompts cinematic, detailed, and visually striking. Specify lighting, camera angle, and atmosphere.
"""

class AgentOrchestrator:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            print("WARNING: GEMINI_API_KEY not set. API calls will fail.")
        
        self.client = genai.Client(api_key=self.api_key)
        
    def generate_story_response(self, user_input: str, state: StoryState) -> dict:
        """Calls the Narrator agent to continue the story or push back."""
        context = state.get_context_summary()
        
        prompt = f"""
Current Story State:
{context}

User Input: {user_input}

Respond with the required JSON format.
"""
        try:
            response = self.client.models.generate_content(
                model='gemini-3.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=NARRATOR_SYSTEM_PROMPT,
                    response_mime_type="application/json",
                    response_schema=NarrationResponse,
                    temperature=0.7
                )
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"Error in Narrator Agent: {e}")
            raise e

    def generate_visual_direction(self, story_text: str, state: StoryState) -> dict:
        """Calls the Visual Director agent to compose scenes based on the story."""
        context = state.get_context_summary()
        
        prompt = f"""
Current Story State:
{context}

Latest Narration: {story_text}

Provide visual direction prompts in the required JSON format.
"""
        try:
            response = self.client.models.generate_content(
                model='gemini-3.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=DIRECTOR_SYSTEM_PROMPT,
                    response_mime_type="application/json",
                    response_schema=DirectorResponse,
                    temperature=0.7
                )
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"Error in Director Agent: {e}")
            return {
                "scene_prompts": ["Cinematic view of the story scene"],
                "mood": "neutral",
                "location": "unknown"
            }
