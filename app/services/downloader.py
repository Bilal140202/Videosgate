import yt_dlp
import os

class Downloader:
    def __init__(self, url: str, output_dir: str):
        self.url = url
        self.output_dir = output_dir

    def download(self):
        ydl_opts = {
            'format': 'bestvideo+bestaudio/best',
            'outtmpl': os.path.join(self.output_dir, 'input_video.%(ext)s'),
            'merge_output_format': 'mp4',
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(self.url, download=True)
            return ydl.prepare_filename(info)
