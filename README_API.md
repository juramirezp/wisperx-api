# API de Transcripción con Detección de Interlocutores

Este servicio expone un endpoint HTTP para transcribir audios y diferenciar los hablantes usando WhisperX.

## Instalación

1. Clona el repositorio y entra al directorio:
   ```bash
   git clone <URL_DEL_REPO>
   cd Kit-Whisperx
   ```
2. Instala las dependencias:
   ```bash
   pip install -r requirements/requirements_cpu.txt
   pip install fastapi uvicorn python-dotenv
   ```
3. Crea un archivo `.env` en la raíz con tu token de Hugging Face y el token de acceso para la API:
   ```env
   HF_TOKEN=tu_token_de_huggingface
   API_ACCESS_TOKEN=tu_token_seguro_para_api
   ```

## Ejecución

Lanza el servidor API:

```bash
uvicorn src.api:app --host 0.0.0.0 --port 8000
```

## Uso del endpoint

### Petición HTTP

- **URL:** `POST /transcribe/`
- **Headers:**
  - `X-Token`: tu token de acceso (debe coincidir con `API_ACCESS_TOKEN`)
- **Body:**
  - `file`: archivo de audio (formato multipart)
  - `language`: idioma (ejemplo: "Spanish")
  - `model_name`: modelo WhisperX (ejemplo: "base")
  - `device`: "cpu" o "cuda"

### Ejemplo con `curl`

```bash
curl -X POST "http://localhost:8000/transcribe/" \
  -H "X-Token: tu_token_seguro_para_api" \
  -F "file=@audio.mp3" \
  -F "language=Spanish" \
  -F "model_name=base" \
  -F "device=cpu"
```

### Ejemplo en Python

```python
import requests

url = "http://localhost:8000/transcribe/"
headers = {"X-Token": "tu_token_seguro_para_api"}
files = {"file": open("audio.mp3", "rb")}
data = {"language": "Spanish", "model_name": "base", "device": "cpu"}
resp = requests.post(url, headers=headers, files=files, data=data)
print(resp.json())
```

## Seguridad

- El acceso está protegido por un token en el header `X-Token`.
- Cambia el valor de `API_ACCESS_TOKEN` en tu `.env` por uno seguro y no lo compartas.
- No expongas el puerto 8000 públicamente sin medidas adicionales (firewall, HTTPS, etc).
- El token de Hugging Face debe tener permisos de lectura.

## Notas

- El resultado incluye la transcripción y los hablantes diferenciados.
- Puedes ajustar los parámetros del modelo y el idioma según tus necesidades.

---

GitHub Copilot
