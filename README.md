# Whisper Video Subtitle Extractor

A Python script that automates the process of extracting subtitles from video files using OpenAI's [Whisper](https://github.com/openai/whisper) model. It batch-processes videos, generates subtitle/transcript files (`.srt`, `.txt`, or `.pdf`), and organizes your workspace by moving processed videos to a separate directory.

## Prerequisites & Installation

To run this script, you need Python installed on your system along with the Whisper library and `ffmpeg`.

### 1. Install system dependencies (`ffmpeg`)
Whisper requires `ffmpeg` to process audio/video files. 
On Ubuntu/Debian:
```bash
sudo apt update && sudo apt install ffmpeg
```

### 2. Install the Python library
Install the `openai-whisper` package using pip:
```bash
pip install -U openai-whisper
```
*(If you want GPU acceleration, ensure you have the appropriate NVIDIA drivers and PyTorch with CUDA support installed).*

### Optional: PDF output
If you want `--output-format pdf`, you must install the PDF dependency:
```bash
pip install fpdf2
```

## Directory Structure

You do not need to create folders manually; the script will handle it upon running.

```text
.
├── extract_subtitles.py    # The main script
├── videos/                 # 📥 PLACE YOUR VIDEOS HERE to be processed
├── subtitles/              # 📤 Output files (.srt/.txt/.pdf) will be saved here
└── processed/              # 📦 Videos are moved here after extraction is complete
```

- **`videos/`**: Drop your `.mp4`, `.mkv`, `.avi`, etc. files into this folder.
- **`subtitles/`**: After processing, you will find your generated output files here (format depends on `--output-format`).
- **`processed/`**: Once a video is successfully processed, it is moved from `videos/` to `processed/` so it isn't processed again on subsequent runs.

## How to Run & Configuration Modes

You can run the script normally to execute with the default settings (English, 'base' model, and 'interval' verbosity):
```bash
python extract_subtitles.py
```

### ⚠️ Note on Downloading Models
**The first time you run the script with a specific model, it will download the model weights to your machine.** This may take some time depending on your internet connection and the size of the model (e.g., the `large` model is several gigabytes). Subsequent runs will be much faster as the model is cached locally.

### Available Arguments

You can customize the script's behavior using the following command-line arguments:

#### 1. `--model`
Changes the Whisper AI model used for transcription. Larger models are more accurate but take longer to run and require more VRAM/Memory.
- **Choices**: `tiny`, `base`, `small`, `medium`, `large`, `turbo`
- **Default**: `base`
```bash
python extract_subtitles.py --model medium
```

#### 2. `--language`
Forces transcription in a specific language using its 2-letter code (e.g., `en` for English, `it` for Italian, `es` for Spanish). 
- **Default**: `en`
```bash
python extract_subtitles.py --language it
```

#### 3. `--verbose-mode`
Controls how much text is printed to your terminal as the video is being processed. 
- **Choices**: 
  - `interval` **(Default)**: Keeps your terminal clean by only printing the transcribed text every 5 minutes of audio duration (e.g., at 05:00, 10:00, 15:00).
  - `all`: Prints every single timestamped segment as it translates. This can flood your terminal on long videos.
  - `none`: Completely silent extraction.
```bash
python extract_subtitles.py --verbose-mode interval
```

#### 4. `--output-format`
Chooses the output file format to be written into `subtitles/`.
- **Choices**: `srt`, `txt`, `pdf`
- **Default**: `srt`
- **Note**: `pdf` requires `fpdf2` (`pip install fpdf2`).
```bash
python extract_subtitles.py --output-format txt
```

**Full Example:**
```bash
python extract_subtitles.py --model small --language en --verbose-mode interval --output-format srt
```

## Terminal Output Structure

When you execute the script, the console output will look like this:

1. **Initialization**: Checks/creates directories and loads the model.
2. **Processing**: Prints the name of the current video and intermittent progress (depending on your `--verbose-mode`).
3. **Completion & Summary**: Moves the file, shows the location of the subtitle, and finally prints a summary of how long each video took to process.

```text
Ensured directory exists: videos
Ensured directory exists: subtitles
Ensured directory exists: processed
Loading Whisper model 'base'...

Processing video: Lecture_1.mp4
[05:02.920 --> 05:04.920]  Just a quick note.
[10:04.140 --> 10:08.500]  Moving on to the next topic...
Subtitles saved to subtitles/Lecture_1.srt
Moved Lecture_1.mp4 to processed/

=== Processing Time Summary ===
Lecture_1.mp4: 2m 14s
```