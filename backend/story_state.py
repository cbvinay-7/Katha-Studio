from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Character(BaseModel):
    name: str
    traits: List[str] = Field(default_factory=list)
    role: str
    current_status: str

class SceneState(BaseModel):
    location: str
    time_of_day: str
    mood: str
    active_characters: List[str] = Field(default_factory=list)
    key_objects: List[str] = Field(default_factory=list)

class StoryState(BaseModel):
    title: Optional[str] = None
    genre: str = "Interactive Story"
    characters: Dict[str, Character] = Field(default_factory=dict)
    current_scene: Optional[SceneState] = None
    plot_events: List[str] = Field(default_factory=list)
    user_choices: List[str] = Field(default_factory=list)
    is_offline_mode: bool = False
    
    def get_context_summary(self) -> str:
        """Returns a string summary of the current story state for prompts."""
        summary = f"Genre: {self.genre}\n"
        if self.title:
            summary += f"Title: {self.title}\n"
        
        summary += "\nCharacters:\n"
        for name, char in self.characters.items():
            summary += f"- {name} ({char.role}): {', '.join(char.traits)}. Status: {char.current_status}\n"
            
        if self.current_scene:
            summary += f"\nCurrent Scene: {self.current_scene.location} at {self.current_scene.time_of_day}. Mood: {self.current_scene.mood}\n"
            
        summary += "\nPlot So Far:\n"
        for i, event in enumerate(self.plot_events):
            summary += f"{i+1}. {event}\n"
            
        return summary
