import os
import json
from openai import OpenAI
from app.core import config

class HighlightDetector:
    def __init__(self, transcript_data: dict):
        self.transcript_data = transcript_data
        
        # Switch to NVIDIA NIM if API key is present, otherwise fallback to OpenAI
        if config.NVIDIA_NIM_API_KEY:
            self.client = OpenAI(
                base_url=config.NVIDIA_NIM_BASE_URL,
                api_key=config.NVIDIA_NIM_API_KEY
            )
            self.model = config.NVIDIA_NIM_MODEL
        else:
            self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            self.model = "gpt-4o"

    def detect_highlights(self):
        full_text = self.transcript_data["full_text"]
        segments = self.transcript_data["segments"]
        
        # Prepare a condensed version of the transcript for the LLM
        # to save tokens and stay within context limits
        condensed_transcript = []
        for seg in segments:
            condensed_transcript.append({
                "start": round(seg["start"], 2),
                "end": round(seg["end"], 2),
                "text": seg["text"]
            })

        prompt = f"""
        Analyze the following video transcript and identify the most engaging, "viral" segments that would make great short-form videos (TikToks, Reels, Shorts). 
        
        Focus on:
        1. Captivating hooks (the first 3-5 seconds must be very strong).
        2. Climax points or high-value information.
        3. Clear, self-contained stories or points.
        
        For each highlight, provide:
        - A catchy title.
        - Start and end timestamps.
        - A brief reason why it's viral.
        - A "virality score" (0-10).

        Transcript:
        {json.dumps(condensed_transcript)}

        Output the result ONLY as a JSON object with a 'highlights' key containing the array of highlights.
        Example:
        {{
          "highlights": [
            {{"title": "The Big Secret", "start": 12.5, "end": 45.0, "reason": "Strong hook and surprising reveal", "score": 9.5}}
          ]
        }}
        """

        # Note: Some NIM models might not support response_format={"type": "json_object"}
        # but Llama-3.1-405b generally does or we can rely on prompt engineering.
        kwargs = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are an expert video editor and social media strategist."},
                {"role": "user", "content": prompt}
            ]
        }
        
        # Only add response_format if it's GPT-4o, for NIM we'll rely on the prompt
        if self.model == "gpt-4o":
            kwargs["response_format"] = { "type": "json_object" }

        response = self.client.chat.completions.create(**kwargs)

        content = response.choices[0].message.content
        
        # Clean content in case of markdown blocks
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
             content = content.split("```")[1].split("```")[0].strip()
        
        try:
            data = json.loads(content)
            if "highlights" in data:
                return data["highlights"]
            return data if isinstance(data, list) else data.get("highlights", [])
        except Exception as e:
            print(f"Error parsing highlights: {e}")
            print(f"Content was: {content}")
            return []
