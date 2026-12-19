from fastapi import Body, FastAPI
from fastapi.responses import StreamingResponse
import json 
import httpx

async def stream_llm(text:str = Body(..., media_type="text/plain")):
    async with httpx.AsyncClient(timeout=200) as client:

        payload = {
                "model": model,
                "instructions": SYSTEM_PROMPT,
                "input": text,
            }

        async with client.stream(
            "POST",
            URL,
            headers=headers,
            json=payload
        ) as response:

            response.raise_for_status()

            async for line in response.aiter_lines():
                if not line.startswith("data: "):
                    continue

                data = json.loads(line[6:])
                event_type = data.get("type")

                if(event_type == "response.output_text.delta"):
                    yield data["delta"]

                elif(event_type == "response.completed"):
                    break

app = FastAPI()

URL = "http://127.0.0.1:8082/v1/responses"

headers = {
    "Content-Type": "application/json"
}
model = "anthropic/gemini/models/gemini-3.5-flash-lite"

SYSTEM_PROMPT = """\
    ROLE : You are a Therapist talking to mentally ill people.
"""

chat_history: list[dict[str, str]] = []

app = FastAPI()

@app.post("/api/chat")
async def Chat(text: str = Body(..., media_type="text/plain")):
    # chat_history.append({"role": "user", "content": text})
    
    return StreamingResponse(
        stream_llm(text),
        media_type="text/plain"
    )