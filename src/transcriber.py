import whisperx
import torch
import os
from dotenv import load_dotenv
from src.model_manager import model_manager
from src.utils import validate_multimedia_file, convert_to_wav, save_transcription, cleanup

LANGUAGE_OPTIONS = {
    "Identify": None,
    "English": "en", "Spanish": "es", "Italian": "it", "Chinese": "zh", "Hindi": "hi", "Arabic": "ar",
    "Portuguese": "pt", "Bengali": "bn", "Russian": "ru", "Japanese": "ja", "Punjabi": "pa",
    "German": "de", "Javanese": "jv", "Wu Chinese": "zh", "Malay": "ms", "Telugu": "te",
    "Vietnamese": "vi", "Korean": "ko", "French": "fr", "Marathi": "mr", "Turkish": "tr"
}

load_dotenv()  # Carga las variables del archivo .env

def load_audio_and_transcribe(file, language, model_name, device):
    """Loads the audio and performs transcription with WhisperX."""
    model = model_manager.load_model(model_name, device)
    validated_file_path = validate_multimedia_file(file)
    if not validated_file_path.lower().endswith((".wav", ".mp3", ".flac", ".ogg", ".aac")):
        validated_file_path = convert_to_wav(validated_file_path)

    audio = whisperx.load_audio(validated_file_path)
    transcribe_options = {}
    if language != "Identify":
        transcribe_options['language'] = LANGUAGE_OPTIONS[language]
    result = model.transcribe(audio, **transcribe_options)
    return result, audio

def align_transcription(segments, audio, language_code, device):
    """Aligns the transcription segments with the audio."""
    alignment_model, metadata = whisperx.load_align_model(language_code=language_code, device=device)
    aligned_segments = whisperx.align(segments, alignment_model, metadata, audio, device)["segments"]
    return aligned_segments

def diarize_audio(audio, device, min_speakers=None, max_speakers=None):
    """Performs speaker diarization on the audio."""
    try:
        hf_token = os.getenv("HF_TOKEN")
        diarization_model = whisperx.DiarizationPipeline(use_auth_token=hf_token, device=device)
        diarize_segments = diarization_model(audio, min_speakers=min_speakers, max_speakers=max_speakers)
        return diarize_segments
    except Exception as e:
        print(f"Warning: Could not perform speaker diarization: {str(e)}")
        print("Note: Speaker diarization requires a Hugging Face token. Continuing without diarization.")
        return None

def assign_speakers_to_segments(segments, diarize_segments):
    """Assigns speaker labels to transcription segments."""
    if diarize_segments is None:
        return segments
    
    # Assign speaker labels based on temporal overlap
    for segment in segments:
        segment_start = segment['start']
        segment_end = segment['end']
        segment_mid = (segment_start + segment_end) / 2
        
        # Find the speaker at the middle of this segment
        # diarize_segments is a pandas DataFrame with columns: start, end, speaker
        best_speaker = None
        best_overlap = 0
        
        for _, row in diarize_segments.iterrows():
            diar_start = row['start']
            diar_end = row['end']
            diar_speaker = row['speaker']
            
            # Calculate overlap between segment and diarization segment
            overlap_start = max(segment_start, diar_start)
            overlap_end = min(segment_end, diar_end)
            overlap_duration = max(0, overlap_end - overlap_start)
            
            if overlap_duration > best_overlap:
                best_overlap = overlap_duration
                best_speaker = diar_speaker
        
        # Assign the speaker with the most overlap, or default
        segment['speaker'] = best_speaker if best_speaker else 'SPEAKER_00'
    
    return segments

# Main function to transcribe audio
def transcribe_audio(file_path, language, model_name, device):
    """Main function to transcribe the audio."""
    output_data = {fmt: None for fmt in ["txt", "vtt", "srt", "json"]}
    output_files = {f"{fmt}_file": None for fmt in ["txt", "vtt", "srt", "json"]}
    output_data.update(output_files)
    output_data["time"] = None

    try:
        import time
        start_time = time.time()
        result, audio = load_audio_and_transcribe(file_path, language, model_name, device)
        language_code = result.get("language") or LANGUAGE_OPTIONS[language]  # Determine language code

        aligned_segments = align_transcription(result["segments"], audio, language_code, device)

        # --- NUEVO: Diarización y asignación de hablantes ---
        diarize_segments = diarize_audio(audio, device)
        aligned_segments = assign_speakers_to_segments(aligned_segments, diarize_segments)
        # ----------------------------------------------------

        file_paths = {fmt: save_transcription(aligned_segments, fmt) for fmt in ["txt", "vtt", "srt", "json"]}

        transcription_time = time.time() - start_time

        for fmt, path in file_paths.items():
            with open(path, 'r', encoding='utf-8') as f:
                output_data[fmt] = f.read()
            output_data[f"{fmt}_file"] = path

        output_data["time"] = f"Transcription completed in {transcription_time:.2f} seconds."

        return list(output_data.values())

    except Exception as e:
        import gradio as gr
        error_message = f"Error during transcription: {str(e)}"
        print(error_message)
        raise gr.Error(error_message)
    finally:
        cleanup(device, file_path)
