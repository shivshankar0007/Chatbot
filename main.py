import os
import json
import sys
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from dotenv import load_dotenv

if sys.platform == 'darwin':
    import locale
    try:
        locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')
    except:
        pass

load_dotenv()

# 🔥 सिर्फ Environment Variable से Key लें (Hardcode बिल्कुल नहीं!)
client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def get_index():
    with open("index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.post("/chat")
async def chat(request: Request):
    data = await request.json()
    user_message = data.get("message", "")

    def generate_response():
        try:
            print(f"📤 Groq को भेजा: {user_message}")
            stream = client.chat.completions.create(
                model="llama-3.3-70b-versatile",  # ✅ नया सपोर्टेड मॉडल
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant."},
                    {"role": "user", "content": user_message}
                ],
                stream=True,
                temperature=0.7
            )
            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    yield f"data: {json.dumps({'text': content}, ensure_ascii=False)}\n\n"
            print("✅ जवाब पूरा भेज दिया")
        except Exception as e:
            print(f"❌ Error: {e}")
            error_msg = f"API Error: {str(e)}"
            yield f"data: {json.dumps({'text': error_msg}, ensure_ascii=False)}\n\n"

    return StreamingResponse(generate_response(), media_type="text/event-stream")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)