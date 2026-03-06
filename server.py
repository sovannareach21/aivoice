from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import edge_tts
import base64
import uvicorn
import os

app = FastAPI()

# បើកសិទ្ធិឱ្យ Frontend ហៅប្រើបានពីគ្រប់ទីកន្លែង (Vercel/GitHub/Local)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class TTSRequest(BaseModel):
    text: str
    voice: str
    rate: str

@app.post("/synthesize")
async def synthesize(request: TTSRequest):
    try:
        # បង្កើតសំឡេងដោយផ្ទាល់ (Direct Stream) មិនបាច់បង្កើត File
        communicate = edge_tts.Communicate(request.text, request.voice, rate=request.rate)
        audio_data = b""
        
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_data += chunk["data"]

        if not audio_data:
            raise Exception("បង្កើតទិន្នន័យសំឡេងមិនបានជោគជ័យ")

        # បំប្លែងជា Base64 ដើម្បីបញ្ជូនទៅឱ្យ HTML
        base64_audio = base64.b64encode(audio_data).decode("utf-8")
        return {"audio": base64_audio}
        
    except Exception as e:
        print(f"Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    # កំណត់ Port ឱ្យដើរបានគ្រប់មជ្ឈដ្ឋាន
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)