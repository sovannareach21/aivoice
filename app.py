from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import edge_tts
import base64
import os
import uvicorn

app = FastAPI()

# បើកសិទ្ធិឱ្យ Frontend ពី Vercel អាចហៅប្រើបាន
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
    # បង្កើតឈ្មោះ File បណ្ដោះអាសន្នជៀសវាងការជាន់គ្នា
    output_file = f"temp_{os.getpid()}.mp3"
    try:
        # ដំណើរការបំប្លែងសំឡេងតាមរយៈ Edge TTS
        communicate = edge_tts.Communicate(request.text, request.voice, rate=request.rate)
        await communicate.save(output_file)

        # អានទិន្នន័យសំឡេង រួចបំប្លែងជា Base64
        with open(output_file, "rb") as f:
            audio_data = base64.b64encode(f.read()).decode("utf-8")
        
        return {"audio": audio_data}
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # លុប File ចោលវិញភ្លាមៗក្រោយពេលបញ្ជូនទិន្នន័យរួច
        if os.path.exists(output_file):
            os.remove(output_file)

if __name__ == "__main__":
    # បើក Server (ប្រើ Port 10000 សម្រាប់ Render)
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)