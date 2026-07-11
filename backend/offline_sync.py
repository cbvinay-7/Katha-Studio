import os
import json
from backend.story_state import StoryState

class OfflineSyncManager:
    def __init__(self, storage_path: str = "katha_offline_state.json"):
        self.storage_path = storage_path
        
    def save_state(self, state: StoryState):
        """
        Saves the story state locally.
        In a full implementation, Gemma 4 would read this state 
        to continue the story if the cloud API disconnects.
        """
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(state.model_dump(), f, indent=4)
            print(f"Offline state saved to {self.storage_path}")
        except Exception as e:
            print(f"Failed to save offline state: {e}")
            
    def load_state(self) -> StoryState:
        """
        Loads the story state from local storage.
        """
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    print(f"Loaded offline state from {self.storage_path}")
                    return StoryState(**data)
            except Exception as e:
                print(f"Failed to load offline state: {e}")
                
        return StoryState()
