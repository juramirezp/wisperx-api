#!/bin/zsh
# Script para iniciar Gradio y FastAPI en paralelo

# Activar entorno virtual si es necesario
# source venv/bin/activate

# Iniciar Gradio (app.py)
python app.py &
GRADIO_PID=$!
echo "Gradio iniciado con PID $GRADIO_PID"

# Iniciar FastAPI (API REST)
uvicorn src.api:app --host 0.0.0.0 --port 8000 &
FASTAPI_PID=$!
echo "FastAPI iniciado con PID $FASTAPI_PID"

# Esperar a que ambos procesos terminen
wait $GRADIO_PID $FASTAPI_PID
