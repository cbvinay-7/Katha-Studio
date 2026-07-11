from backend.story_state import StoryState
from backend.agent_orchestrator import AgentOrchestrator
from backend.offline_sync import OfflineSyncManager

class StoryEngine:
    def __init__(self):
        self.sync_manager = OfflineSyncManager()
        self.state = self.sync_manager.load_state()
        self.orchestrator = AgentOrchestrator()
        
    def process_user_input(self, user_input: str) -> dict:
        """
        Main entry point for conversational story processing.
        1. User speaks
        2. Narrator writes story or pushes back
        3. Director plans visual prompts (if narration updated)
        4. Return response to UI
        """
        # Save user choice
        self.state.user_choices.append(user_input)
        
        # 1. Narrator Agent processes input
        try:
            narrator_result = self.orchestrator.generate_story_response(user_input, self.state)
            self.state.is_offline_mode = False
        except Exception as e:
            print(f"Cloud API failed, falling back to local model: {e}")
            self.state.is_offline_mode = True
            if not hasattr(self, 'offline_agent'):
                from backend.offline_agent import OfflineNarratorAgent
                self.offline_agent = OfflineNarratorAgent()
            narrator_result = self.offline_agent.generate_story_response(user_input, self.state)
        
        msg_type = narrator_result.get("type", "narration")
        text = narrator_result.get("text", "")
        plot_update = narrator_result.get("plot_update")
        
        if plot_update:
            self.state.plot_events.append(plot_update)
            
        result = {
            "type": msg_type,
            "text": text,
            "scene_prompts": []
        }
        
        # 2. Visual Director Agent plans scenes if it's a narration
        if msg_type == "narration":
            director_result = self.orchestrator.generate_visual_direction(text, self.state)
            prompts = director_result.get("scene_prompts", [])
            result["scene_prompts"] = prompts
            
            # Update state with director's choices
            if not self.state.current_scene:
                from backend.story_state import SceneState
                self.state.current_scene = SceneState(
                    location=director_result.get("location", "Unknown"),
                    time_of_day="Unknown",
                    mood=director_result.get("mood", "Neutral")
                )
            else:
                self.state.current_scene.location = director_result.get("location", self.state.current_scene.location)
                self.state.current_scene.mood = director_result.get("mood", self.state.current_scene.mood)
                
        # Save state for offline fallback
        self.sync_manager.save_state(self.state)
                
        return result
