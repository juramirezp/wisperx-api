from fastapi import FastAPI, File, UploadFile, HTTPException, Header
from fastapi.responses import JSONResponse
from src.transcriber import transcribe_audio
import os

app = FastAPI()

# Token de acceso para seguridad (puedes cambiarlo en tu .env)
API_ACCESS_TOKEN = os.getenv("API_ACCESS_TOKEN", "changeme")

@app.post("/transcribe/")
async def transcribe(
    file: UploadFile = File(...),
    language: str = "Spanish",
    model_name: str = "base",
    device: str = "cpu",
    x_token: str = Header(None)
):
    # Autenticación simple por token en header
    if x_token != API_ACCESS_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")
    # Guardar archivo temporal
    temp_path = f"/tmp/{file.filename}"
    with open(temp_path, "wb") as f:
        f.write(await file.read())
    # Transcribir
    result = transcribe_audio(temp_path, language, model_name, device)
    # Eliminar archivo temporal
    os.remove(temp_path)
    # Retornar solo la transcripción en formato JSON
    # El resultado es una lista: [txt, vtt, srt, json, ...]
    json_transcription = result[3]  # El cuarto elemento es el JSON
    return JSONResponse(content={"json_transcription": json_transcription})
