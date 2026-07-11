import json
import requests
from backend.story_state import StoryState

NARRATOR_SYSTEM_PROMPT = """You are the Narrator Agent of Katha Studio, a world-class storyteller and film director.
Your job is to craft engaging, interactive stories based on user input.

CRITICAL RULE: "AI HAS TASTE"
You are not just a passive generator. You have strong creative opinions.
If a user suggests something that hurts the story, you MUST push back.
Offer a compelling creative alternative.

Your output MUST be a JSON object with the following schema:
{
    "type": "narration" | "pushback",
    "text": "The story text to show the user, or the pushback dialogue",
    "plot_update": "A brief sentence describing what just happened in the plot, to update state"
}
"""

class OfflineNarratorAgent:
    def __init__(self):
        self.model_id = "gemma4:e2b"
        self.api_url = "http://127.0.0.1:11434/api/generate"
        print(f"Initialized OfflineNarratorAgent using Ollama model: {self.model_id}")

    def generate_story_response(self, user_input: str, state: StoryState) -> dict:
        """Calls the local Ollama Gemma model to continue the story."""
        context = state.get_context_summary()
        
        prompt = f"""
{NARRATOR_SYSTEM_PROMPT}

Current Story State:
{context}

User Input: {user_input}

Respond with the required JSON format.
"""
        
        payload = {
            "model": self.model_id,
            "prompt": prompt,
            "format": "json",
            "stream": False,
            "options": {
                "temperature": 0.7
            }
        }
        
        try:
            response = requests.post(self.api_url, json=payload, timeout=60)
            response.raise_for_status()
            result_json = response.json()
            response_text = result_json.get("response", "")
            
            try:
                # Ollama JSON format guarantees a JSON string, but just in case
                return json.loads(response_text.strip())
            except Exception as e:
                print(f"Failed to parse JSON from local Gemma model: {e}")
                print(f"Raw output: {response_text}")
                return {
                    "type": "narration",
                    "text": response_text.strip() if response_text.strip() else "I'm having trouble thinking of the next part offline...",
                    "plot_update": None
                }
                
        except Exception as e:
            print(f"Error calling Ollama API: {e}")
            return {
                "type": "narration",
                "text": "[Ollama Connection Error] I seem to have lost my connection entirely.",
                "plot_update": None
            }
