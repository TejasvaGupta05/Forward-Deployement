from fastapi import Body, FastAPI
import json 
import httpx
from AI_Tools.Calculator import CalTool
from AI_Tools.CurrencyExchange import CurrencyExchange
from AI_Tools.WeatherAPI import WeatherAPI

calc = CalTool()
currency_exchange = CurrencyExchange()
weather = WeatherAPI()
tools = {
    "cal": calc,
    "currency_exchange": currency_exchange,
    "weather": weather,
}
URL = "http://127.0.0.1:8082/v1/responses"

headers = {
    "Content-Type": "application/json"
}
model = "anthropic/gemini/models/gemini-3.5-flash-lite"

SYSTEM_PROMPT = """\
Constraints:
- Use cal for basic arithmetic, weather for current conditions in a city, and currency_exchange for exchange rates.
- If you use a tool, answer in human language.
- You may call multiple tools when solving multiple step request.
- Never invent Current Weather condition or Currency exchange rate.
"""

chat_history: list[dict[str, str]] = []

app = FastAPI()

def StreamExtraction(response_text):
    for line in response_text.splitlines():
        if line.startswith("data: "):
            data = json.loads(line[6:])
            if data.get("type") == "response.output_item.done":
                item = data.get("item", {})
                if item.get("type") == "function_call":
                    return item
            if data.get("type") == "response.output_text.done":
                return data["text"]
    return ""    

@app.post("/api/chat")
def Chat(text: str = Body(..., media_type="text/plain")):
    chat_history.append({"role": "user", "content": text})
    payload = {
        "model": model,
        "instructions": SYSTEM_PROMPT,
        "input": chat_history,
        "tools": [
            CalTool.definition,
            CurrencyExchange.definition,
            WeatherAPI.definition,
        ],
    }

    response = httpx.post(
        url=URL,
        headers=headers,
        json=payload,
    )
    Model_Out = StreamExtraction(response_text=response.text)
    if isinstance(Model_Out, dict):
        call_id = Model_Out["call_id"]
        arguments = Model_Out["arguments"]
        chat_history.append({
            "type": "function_call",
            "call_id": call_id,
            "name": Model_Out["name"],
            "arguments": arguments if isinstance(arguments, str) else json.dumps(arguments),
        })
        try:
            result = tools[Model_Out["name"]].execute(arguments)
            tool_output = {"result": result}
        except (TypeError, ValueError, ZeroDivisionError, httpx.HTTPError) as error:
            tool_output = {"error": str(error)}
        chat_history.append({
            "type": "function_call_output",
            "call_id": call_id,
            "output": json.dumps(tool_output),
        })
        payload["input"] = chat_history
        response = httpx.post(url=URL, headers=headers, json=payload)
        Model_Out = StreamExtraction(response_text=response.text)

    chat_history.append({"role": "assistant", "content": Model_Out})
    return Model_Out

