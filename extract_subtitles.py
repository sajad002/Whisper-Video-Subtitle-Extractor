#!/usr/bin/env python3
import os
import shutil
import time
import argparse
import sys
import whisper
from whisper.utils import get_writer

class WhisperIntervalFilter:
    """Intercepts prints from Whisper and only displays them if they cross a given minute interval."""
    def __init__(self, sys_stdout, interval_mins=5):
        self.sys_stdout = sys_stdout
        self.interval_mins = interval_mins
        self.next_threshold_mins = 0
        self.skip_next_newline = False
        
    def write(self, data):
        # Whisper usually calls write() with the text, then write() with "\n".
        # If we skipped the text, we should also skip the trailing newline.
        if data == "\n" and self.skip_next_newline:
            self.skip_next_newline = False
            return
            
        if data.startswith("[") and "-->" in data:
            time_str = data.split("-->")[0].strip(" [")
            parts = time_str.split(":")
            try:
                if len(parts) == 3:
                    h, m, s = parts
                    total_mins = int(h) * 60 + int(m)
                elif len(parts) == 2:
                    m, s = parts
                    total_mins = int(m)
                else:
                    total_mins = 0
            except ValueError:
                total_mins = 0
                
            if total_mins >= self.next_threshold_mins:
                self.sys_stdout.write(data)
                # Next threshold will be the next multiple of interval_mins
                self.next_threshold_mins = (total_mins // self.interval_mins + 1) * self.interval_mins
                self.skip_next_newline = False
            else:
                self.skip_next_newline = True
        else:
            self.sys_stdout.write(data)
            self.skip_next_newline = False

    def flush(self):
        self.sys_stdout.flush()

def main():
    # Setup argparse for command line arguments
    parser = argparse.ArgumentParser(description="Extract subtitles from videos using Whisper.")
    parser.add_argument("--model", type=str, default="base", help="Whisper model to use (tiny, base, small, medium, large, turbo). Default is 'base'.")
    parser.add_argument("--language", type=str, default="en", help="Language for transcription (default: 'en').")
    parser.add_argument("--verbose-mode", type=str, choices=["none", "all", "interval"], default="interval", help="Verbosity: 'none', 'all', or 'interval' (default). 'interval' prints every 5 min of audio.")
    args = parser.parse_args()

    videos_dir = 'videos'
    subtitles_dir = 'subtitles'
    processed_dir = 'processed'

    # Create directories if they don't exist
    for directory in [videos_dir, subtitles_dir, processed_dir]:
        os.makedirs(directory, exist_ok=True)
        print(f"Ensured directory exists: {directory}")

    # Check if there are any files to process
    if not os.path.exists(videos_dir) or not os.listdir(videos_dir):
        print(f"No videos found in '{videos_dir}' directory. Please add some videos and try again.")
        return

    # Load the Whisper model specified by the user
    print(f"Loading Whisper model '{args.model}'...")
    model = whisper.load_model(args.model)

    video_extensions = ('.mp4', '.mkv', '.avi', '.mov', '.flv', '.wmv')
    
    # List to store the processing times
    processing_results = []

    # Iterate through files in the videos directory
    for filename in os.listdir(videos_dir):
        filepath = os.path.join(videos_dir, filename)
        
        if os.path.isfile(filepath) and filename.lower().endswith(video_extensions):
            print(f"\nProcessing video: {filename}")
            
            start_time = time.time()
            
            # Start transcription with selected verbosity mode
            # fp16=False prevents NaN errors on certain NVIDIA GPUs
            if args.verbose_mode == "none":
                result = model.transcribe(filepath, verbose=False, fp16=False, language=args.language)
            elif args.verbose_mode == "all":
                result = model.transcribe(filepath, verbose=True, fp16=False, language=args.language)
            else:
                # 'interval' mode
                original_stdout = sys.stdout
                sys.stdout = WhisperIntervalFilter(original_stdout, interval_mins=5)
                try:
                    result = model.transcribe(filepath, verbose=True, fp16=False, language=args.language)
                finally:
                    sys.stdout = original_stdout
            
            # Save subtitle
            # getting the base name without extension
            basename = os.path.splitext(filename)[0]
            
            # Save as SRT
            writer = get_writer("srt", subtitles_dir)
            writer(result, filepath)
            
            print(f"Subtitles saved to {subtitles_dir}/{basename}.srt")
            
            # Move processed video
            processed_filepath = os.path.join(processed_dir, filename)
            # handle case where file already exists in processed to avoid overwrite error if desired, but standard move overwrites
            shutil.move(filepath, processed_filepath)
            print(f"Moved {filename} to {processed_dir}/")
            
            elapsed_time = time.time() - start_time
            mins, secs = divmod(elapsed_time, 60)
            processing_results.append(f"{filename}: {int(mins)}m {int(secs)}s")
            
        elif os.path.isfile(filepath):
            print(f"Skipping non-video file: {filename}")

    # Print summary of times
    if processing_results:
        print("\n=== Processing Time Summary ===")
        for result in processing_results:
            print(result)

if __name__ == "__main__":
    main()
