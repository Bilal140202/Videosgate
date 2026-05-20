import cv2
import mediapipe as mp
import subprocess
import os
import numpy as np

class Cropper:
    def __init__(self, video_path: str, highlight: dict, output_dir: str):
        self.video_path = video_path
        self.highlight = highlight
        self.output_dir = output_dir
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5)

    def _get_face_center(self, frame):
        results = self.face_detection.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if results.detections:
            # Get the first face detected (assuming main speaker)
            bbox = results.detections[0].location_data.relative_bounding_box
            center_x = bbox.xmin + (bbox.width / 2)
            return center_x
        return 0.5  # Default to center

    def crop(self, filename: str):
        output_path = os.path.join(self.output_dir, filename)
        start_time = self.highlight["start"]
        duration = self.highlight["end"] - start_time
        
        cap = cv2.VideoCapture(self.video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # We need to find the face center for the segment
        # To be efficient, we'll sample every few frames during the segment
        cap.set(cv2.CAP_PROP_POS_MSEC, start_time * 1000)
        
        centers = []
        num_samples = 10
        interval = int((duration * fps) / num_samples)
        if interval <= 0: interval = 1

        for i in range(num_samples):
            ret, frame = cap.read()
            if not ret: break
            centers.append(self._get_face_center(frame))
            for _ in range(interval - 1):
                cap.grab()
        
        cap.release()
        
        avg_center_x = sum(centers) / len(centers) if centers else 0.5
        
        # Target aspect ratio 9:16
        target_aspect = 9 / 16
        current_aspect = width / height
        
        if current_aspect > target_aspect:
            # Video is wider than 9:16, need to crop sides
            new_width = int(height * target_aspect)
            new_height = height
            # Center the crop around avg_center_x
            x_center = int(avg_center_x * width)
            x_start = x_center - (new_width // 2)
            # Ensure within bounds
            x_start = max(0, min(x_start, width - new_width))
            y_start = 0
        else:
            # Video is narrower or equal to 9:16, just scale/pad (rare for YouTube)
            new_width = width
            new_height = int(width / target_aspect)
            x_start = 0
            y_start = (height - new_height) // 2 # Should be 0 or handled differently
            y_start = max(0, y_start)

        # Generate FFmpeg command for crop and scale
        cmd = [
            'ffmpeg', '-y',
            '-ss', str(start_time),
            '-t', str(duration),
            '-i', self.video_path,
            '-vf', f'crop={new_width}:{new_height}:{x_start}:{y_start},scale=720:1280',
            '-c:v', 'libx264', '-crf', '23', '-preset', 'veryfast',
            '-c:a', 'copy',
            output_path
        ]
        
        subprocess.run(cmd, check=True)
        return output_path
