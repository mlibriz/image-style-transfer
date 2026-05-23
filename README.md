# Image Style Transfer

[![PyPI version](https://img.shields.io/pypi/v/image-style-transfer.svg)](https://pypi.org/project/image-style-transfer/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)

This project takes input photos and restyles them using the Gemini API to match a specific reference image's artistic medium, color grading, and texture. It is designed to generate consistent, high-quality 4K landscape assets, optimized primarily for TV screens (like the Samsung Frame TV).

---

## Primary Use Cases

### 🎨 Unified Art Style for Samsung Frame TV
The primary inspiration for this tool is **creating a cohesive, custom art collection for a Frame TV display**. 
* **The Problem**: Displaying a random mix of family photos, phone snapshots, and vacation pictures on a Frame TV can look disorganized and clash with your room's decor.
* **The Solution**: Use this tool to process all your personal photos against a single reference style (e.g., a vintage sepia sketch, charcoal drawing, watercolor wash, or oil painting). The AI restyles every image so they share identical color grading, strokes, and canvas textures. Your TV display will look like a professionally curated art gallery while showcasing your own memories.

### 🖼 Other Use Cases
* **Consistent Desktop/Tablet Wallpapers**: Restyle your favorite images to share a uniform aesthetic across all your device backgrounds.
* **Digital Art Framing & Galleries**: Prep personal photography for display in digital frames.
* **Cohesive Website/Blog Graphics**: Instantly unify stock photography or custom illustrations to match your brand's style.

---

## Key Capabilities & Features

### 1. Graceful Aspect Ratio & Border Handling
* **Prevention of Anamorphic Distortion**: The application strictly prevents stretching, squashing, or distorting your source photos to fit the 16:9 canvas. Proportions of subjects, people, and objects are always preserved exactly.
* **Smart Layout Adaptations**:
  * **Landscape Photos**: Processed full-bleed, edge-to-edge.
  * **Portrait/Narrow Photos**: The system centers the photo, maintains its correct aspect ratio, and uses a fallback prompt instruction to generate a **graceful artistic bleed** (watercolor washes, painterly strokes, and soft vignetting) to fill the empty horizontal space on the sides. This creates a natural, blended frame for your images.

### 2. Hallucination Prevention & Control
* **Pure Style Transfer**: The prompt constraints instruct the Gemini model to copy **only** the artistic medium (pencil strokes, hatching, paper texture, and sepia washes).
* **Subject Exclusion**: The model is explicitly barred from copying physical objects, subjects, or landmarks from the reference image (e.g. copying a tree or a water railing into your family photos).
* **Vessel-free Reference Support**: By supporting a folder-based system, you can supply a custom, people-free scenic style template to completely isolate the artistic medium from the subject matter, minimizing AI hallucinations.

### 3. Production-Grade Error Handling
* **429 Rate Limit Mitigation**: API rate limit errors (such as `RESOURCE_EXHAUSTED` / HTTP 429) are caught and handled automatically. The tool will retry the API call up to **3 times** using an **exponential backoff delay** (waiting 15 seconds, then 30 seconds) to let your rate limit window reset.
* **Fault-Tolerant Batching**: If an image repeatedly fails after 3 attempts, the error is logged, the file is skipped, and the batch processing moves to the next image in the queue without crashing the script.

### 4. Structured Logging & Resumption
* **Dual Logging**: Built with Python's standard `logging` module. Real-time run status is output to the console, and a permanent history log is written to `output/processing_log.txt`.
* **Resume-on-Failure**: When executing a large folder run, the tool checks if a styled version of the file already exists in the output folder. If it does, it skips it. If the script is interrupted or fails due to network loss, you can rerun it immediately, and it will pick up right where it left off.

---

## Project Structure
- `src/image_style_transfer/transform_images.py`: The core Python script that handles image processing, HEIC conversion, and communication with the Gemini API.
- `Run Image Style Transfer.bat`: A convenient batch script to create a virtual environment, install the package, and run the style transfer CLI on Windows.
- `input/`: Directory for placing your source images (supports JPG, PNG, HEIC, WEBP).
- `output/`: Directory where the restyled 4K 16:9 images are saved.
- `reference/`: Directory containing your style reference image.

---

## Customizing the Style Reference

The `reference/` directory contains the style template used by the app. 

### How to Change the Style:
1. Open the [reference/](reference/) folder.
2. Delete the existing image and drop in **exactly one image** of the new style you want to apply.
3. **The file name and extension (PNG, JPG, HEIC, WEBP) do not matter**. The application will automatically scan the folder and use the first image it finds as the style blueprint.

---

## Prerequisites
- Python 3.8 or higher
- A valid Gemini API key. If the `GEMINI_API_KEY` environment variable is not set, the CLI will look for a `.env` file or prompt you to enter it (saving it to `.env` for future runs).

---

## Installation & Usage

### Windows (Quick Start)
Simply double-click `Run Image Style Transfer.bat`. This script will:
1. Create a local Python virtual environment (`.venv`) if it doesn't exist.
2. Install the application in editable mode (`pip install -e .`).
3. Setup a `.env` file with your Gemini API key if needed.
4. Execute the style transfer program.

### Manual Installation (All Platforms)

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/mlibriz/image-style-transfer.git
   cd image-style-transfer
   ```
2. **Create and Activate a Virtual Environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
   ```
3. **Install the Package**:
   ```bash
   pip install -e .
   ```
4. **Configure your API Key**:
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```
5. **Run the CLI**:
   ```bash
   image-style-transfer
   ```

---

## CLI Options

By default, the tool searches the current working directory for `input/`, `output/`, and `reference/`. You can customize these by passing arguments:

```bash
image-style-transfer --input my_inputs/ --output my_outputs/ --reference my_style_folder/ --run-type full
```

### Options List
- `-i, --input PATH`: Directory containing input images or path to a single image (default: `input`).
- `-o, --output PATH`: Directory where restyled images are saved (default: `output`).
- `-r, --reference PATH`: Path to style reference folder or file (default: `reference`).
- `-t, --run-type {single,full}`: Run mode: `'single'` for a single image, or `'full'` for processing a whole folder.

Run with `--help` to see all options:
```bash
image-style-transfer --help
```

---

## Contributing

Contributions are welcome! Please check out [CONTRIBUTING.md](CONTRIBUTING.md) for instructions on setting up a development environment and running tests.

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Author

**Michael Librizzi**
- GitHub: [@mlibriz](https://github.com/mlibriz)
- Email: mlibriz26@gmail.com
