import asyncio
from google import genai
from dotenv import load_dotenv

load_dotenv()

def main():
    client = genai.Client()
    for m in client.models.list():
        if "live" in m.name or "2.0" in m.name:
            print(m.name)

if __name__ == "__main__":
    main()
