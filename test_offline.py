import asyncio
import websockets
import json

async def test_offline():
    uri = "ws://127.0.0.1:8000/ws/story"
    async with websockets.connect(uri) as websocket:
        # Receive greeting
        greeting = await websocket.recv()
        print(f"< {greeting}")

        # Send test input
        payload = {"type": "user_input", "content": "I walk into the dark forest."}
        await websocket.send(json.dumps(payload))
        print(f"> {payload}")

        # Wait for responses
        for _ in range(3): # Should receive agent_pushback, story_text, etc
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=20.0)
                print(f"< {response}")
            except asyncio.TimeoutError:
                print("Timed out waiting for response.")
                break

if __name__ == "__main__":
    asyncio.run(test_offline())
