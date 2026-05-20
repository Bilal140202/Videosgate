from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip
import os

class Captioner:
    def __init__(self, video_path: str, transcript_data: dict, output_dir: str, highlight_start: float = 0):
        self.video_path = video_path
        self.transcript_data = transcript_data
        self.output_dir = output_dir
        self.highlight_start = highlight_start

    def add_captions(self, filename: str):
        video = VideoFileClip(self.video_path)
        clips = [video]
        
        # High-impact social media font
        font = 'DejaVu-Sans-Bold'
        fontsize = 65
        color = 'white'
        highlight_color = 'yellow'
        stroke_color = 'black'
        stroke_width = 2.5
        
        all_words = []
        for segment in self.transcript_data.get("segments", []):
            if "words" in segment and segment["words"]:
                all_words.extend(segment["words"])
            else:
                # Fallback to segment if words are missing
                all_words.append({
                    "word": segment["text"],
                    "start": segment["start"],
                    "end": segment["end"]
                })

        # Hormozi style: Very fast, usually 1-2 words at a time
        chunk_size = 2 
        for i in range(0, len(all_words), chunk_size):
            chunk = all_words[i:i + chunk_size]
            
            chunk_start = chunk[0]["start"] - self.highlight_start
            chunk_end = chunk[-1]["end"] - self.highlight_start
            
            # Skip if outside video duration
            if chunk_end <= 0 or chunk_start >= video.duration:
                continue
                
            chunk_start = max(0, chunk_start)
            chunk_end = min(video.duration, chunk_end)
            
            # Punchy uppercase text
            full_text = " ".join([w["word"].strip().upper() for w in chunk])
            
            try:
                # Shadow/Stroke Effect using MoviePy's stroke
                # We'll also use a small pop-in animation effect if we had more time,
                # but for now, clean high-contrast text is key.
                
                txt_clip = TextClip(
                    full_text, 
                    fontsize=fontsize, 
                    color=color, 
                    font=font,
                    stroke_color=stroke_color,
                    stroke_width=stroke_width,
                    method='caption',
                    size=(video.w * 0.9, None),
                    align='center'
                ).set_start(chunk_start).set_duration(chunk_end - chunk_start).set_position(('center', video.h * 0.7))
                
                # To make it even more "Hormozi", we could alternate colors or add a background box.
                # Let's add a slight yellow tint to every other chunk for variety.
                if (i // chunk_size) % 2 == 1:
                    txt_clip = txt_clip.set_color(highlight_color)

                clips.append(txt_clip)
                
            except Exception as e:
                print(f"Error creating text clip: {e}")

        final_video = CompositeVideoClip(clips)
        output_path = os.path.join(self.output_dir, filename)
        
        # Write with optimized settings for quick shipping
        final_video.write_videofile(output_path, codec='libx264', audio_codec='aac', fps=video.fps, threads=4, preset='ultrafast')
        
        return output_path
