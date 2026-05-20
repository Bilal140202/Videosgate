from faster_whisper import WhisperModel
import os

class Transcriber:
    def __init__(self, video_path: str, model_size: str = "base"):
        self.video_path = video_path
        self.model_size = model_size

    def transcribe(self):
        # In a real production app, you might want to load the model once and reuse it.
        # For simplicity and to avoid memory issues in the initial setup, we load it here.
        # device="cpu" is safer for general environments without GPU.
        model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
        
        segments, info = model.transcribe(self.video_path, beam_size=5, word_timestamps=True)
        
        results = []
        full_text = ""
        for segment in segments:
            segment_dict = {
                "start": segment.start,
                "end": segment.end,
                "text": segment.text,
                "words": []
            }
            if segment.words:
                for word in segment.words:
                    segment_dict["words"].append({
                        "word": word.word,
                        "start": word.start,
                        "end": word.end,
                        "probability": word.probability
                    })
            results.append(segment_dict)
            full_text += segment.text + " "
            
        return {
            "full_text": full_text.strip(),
            "segments": results,
            "language": info.language
        }
