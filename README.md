# **WhisperX Local Installation Kit**

![Interface](docs/interface.png)

## **Descripción General**

Este proyecto permite la instalación y uso local de WhisperX, un sistema avanzado de transcripción de audio basado en OpenAI Whisper, optimizado para hardware local con o sin GPU. Incluye:
- Interfaz gráfica con Gradio para transcripción manual.
- API REST para integración automática vía HTTP.
- Detección y diferenciación de interlocutores (diarización de hablantes).

---

## **Requisitos**
- Miniconda
- CUDA (solo para usuarios con GPU NVIDIA)
- Python 3.8+

---

## **Estructura de Archivos**
- `environment-cuda.yml` / `environment-cpu.yml`: Configuración para instalación automática según hardware.
- `app.py`: Interfaz gráfica Gradio para transcripción.
- `src/api.py`: API REST para transcripción vía HTTP.
- `src/transcriber.py`: Lógica principal de transcripción y diarización.
- `run_services.sh`: Script para iniciar Gradio y el API en paralelo.
- `README_API.md`: Documentación específica del API.
- `requirements/`: Requerimientos Python para CPU/GPU.

---

## **Instalación**

### **Windows**
- Con GPU NVIDIA: Ejecuta `setup_environment_cuda.bat`.
- Sin GPU: Ejecuta `setup_environment_cpu.bat`.

### **General (Linux/Mac/Windows)**
1. Instala Miniconda: [Guía oficial](https://docs.anaconda.com/free/miniconda/)
2. Instala CUDA si tienes GPU: [Descargar CUDA](https://developer.nvidia.com/cuda-toolkit-archive)
3. Clona el repositorio y entra al directorio:
   ```bash
   git clone <URL_DEL_REPO>
   cd Kit-Whisperx
   ```
4. Instala dependencias:
   ```bash
   pip install -r requirements/requirements_cpu.txt
   pip install fastapi uvicorn python-dotenv
   ```
5. Crea un archivo `.env` en la raíz con:
   ```env
   HF_TOKEN=tu_token_de_huggingface
   API_ACCESS_TOKEN=tu_token_seguro_para_api
   ```

---

## **Inicialización del Servicio**

Para iniciar tanto la interfaz gráfica como el API REST, ejecuta:

```bash
./run_services.sh
```

Esto lanzará:
- Gradio en el puerto 7860 (por defecto)
- API REST en el puerto 8000

---

## **Uso de la Interfaz Gráfica (Gradio)**

1. Sube tu archivo de audio/video.
2. Selecciona idioma, modelo y dispositivo.
3. Haz clic en "Start Transcription".
4. Descarga la transcripción en TXT, VTT, SRT o JSON.
5. Los diálogos se diferencian por hablante (SPEAKER_00, SPEAKER_01, etc).

---

## **Uso del API REST**

### Endpoint principal
- **URL:** `POST /transcribe/`
- **Headers:**
  - `X-Token`: tu token de acceso (debe coincidir con `API_ACCESS_TOKEN`)
- **Body:**
  - `file`: archivo de audio (multipart)
  - `language`: idioma (ejemplo: "Spanish")
  - `model_name`: modelo WhisperX (ejemplo: "base")
  - `device`: "cpu" o "cuda"

### Ejemplo de petición con `curl`
```bash
curl -X POST "http://localhost:8000/transcribe/" \
  -H "X-Token: tu_token_seguro_para_api" \
  -F "file=@audio.mp3" \
  -F "language=Spanish" \
  -F "model_name=base" \
  -F "device=cpu"
```

### Respuesta
```json
{
  "json_transcription": [
    {"start": 0.0, "end": 2.0, "text": "Hola", "speaker": "SPEAKER_00"},
    {"start": 2.1, "end": 4.0, "text": "¿Cómo estás?", "speaker": "SPEAKER_01"}
  ]
}
```

---

## **Seguridad**
- El API REST requiere autenticación por token (`X-Token` en el header).
- Cambia el valor de `API_ACCESS_TOKEN` en tu `.env` por uno seguro.
- No expongas el puerto 8000 públicamente sin protección adicional (firewall, HTTPS, etc).
- El token de Hugging Face debe tener permisos de lectura.

---

## **Autores y Créditos**
- [MISTER CONTENTS](https://mistercontenidos.com/)
- [Ricardo Gonzalez](https://www.linkedin.com/in/pedrocuervomkt/)
- Basado en [WhisperX](https://github.com/m-bain/whisperX) y [Faster Whisper](https://github.com/SYSTRAN/faster-whisper)

---

## **Idiomas**
- [Español](docs/README_ES.md)
- [Portugués](docs/README_PT.md)

---

## **Changelog**

### [1.1.0] - 2024-08-06
- Modelo por defecto "Medium" para CUDA y CPU
- Compute type optimizado para cada hardware
- Detección y diferenciación de hablantes en la transcripción
- API REST con autenticación por token

---

GitHub Copilot
