import requests
import time
import sys
import argparse

def main():
    parser = argparse.ArgumentParser(description="End-to-end verification script for AI Shorts Maker")
    parser.add_argument("--url", type=str, default="https://www.youtube.com/watch?v=dQw4w9WgXcQ", help="YouTube URL to process")
    parser.add_argument("--api-base", type=str, default="http://localhost:8000/api/v1", help="Base URL for the API")
    parser.add_argument("--poll-interval", type=int, default=10, help="Polling interval in seconds")
    
    args = parser.parse_args()
    
    youtube_url = args.url
    api_base = args.api_base
    poll_interval = args.poll_interval

    print(f"[*] Starting end-to-end verification for URL: {youtube_url}")
    
    # 1. Submit the video for processing
    print(f"[*] Submitting video to {api_base}/process...")
    try:
        response = requests.post(
            f"{api_base}/process",
            json={"youtube_url": youtube_url},
            timeout=10
        )
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"[!] Error connecting to API: {e}")
        print("[!] Make sure the FastAPI server is running.")
        sys.exit(1)

    data = response.json()
    task_id = data.get("task_id")
    if not task_id:
        print("[!] No task_id returned from API.")
        sys.exit(1)
        
    print(f"[+] Task submitted successfully. Task ID: {task_id}")

    # 2. Poll for status
    print(f"[*] Polling for status every {poll_interval} seconds...")
    start_time = time.time()
    
    while True:
        try:
            status_response = requests.get(f"{api_base}/status/{task_id}", timeout=10)
            status_response.raise_for_status()
            status_data = status_response.json()
            
            status = status_data.get("status")
            elapsed = int(time.time() - start_time)
            print(f"    - Current Status: {status} (Elapsed: {elapsed}s)")
            
            if status == "SUCCESS":
                print("\n[+--- VIDEO PROCESSING COMPLETE ---+]")
                result = status_data.get("result")
                if result:
                    print(f"[*] Session ID: {result.get('session_id')}")
                    print("[*] Processed Clips:")
                    for idx, clip in enumerate(result.get("clips", [])):
                        print(f"\n    Clip {idx + 1}:")
                        print(f"    - Title: {clip.get('title')}")
                        print(f"    - Score: {clip.get('score')}")
                        print(f"    - Reason: {clip.get('reason')}")
                        print(f"    - URL: {clip.get('url')}")
                else:
                    print("[!] Task succeeded but no result data found.")
                break
                
            elif status == "FAILURE":
                print(f"\n[!] Task failed.")
                print(f"[!] Error: {status_data.get('error')}")
                sys.exit(1)
                
            elif status == "REVOKED":
                print(f"\n[!] Task was revoked.")
                sys.exit(1)
                
        except requests.exceptions.RequestException as e:
            print(f"\n[!] Error polling status: {e}")
            # We'll retry a few times on connection errors
            pass
            
        time.sleep(poll_interval)

if __name__ == "__main__":
    main()
