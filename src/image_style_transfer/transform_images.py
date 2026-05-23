import os
import argparse
import time
import logging
from pathlib import Path
from datetime import datetime
from PIL import Image
from pillow_heif import register_heif_opener
from google import genai
from google.genai import types
from google.genai.errors import APIError
from dotenv import load_dotenv

# Register HEIF opener so PIL can open .heic files
register_heif_opener()

# Load environment variables from .env file if present
load_dotenv()

# Configure logger
logger = logging.getLogger("image_style_transfer")


def style_image(
    client: genai.Client,
    reference_image: Image.Image,
    input_path: Path,
    output_path: Path,
    max_retries: int = 3,
    backoff_factor: int = 15,
) -> bool:
    """Restyles a single image using the Gemini API to match a reference style.

    Supports retrying on 429 Rate Limit errors with backoff.
    """
    try:
        input_image = Image.open(input_path)
        if input_image.mode != "RGB":
            input_image = input_image.convert("RGB")
    except Exception as e:
        logger.error(f"Failed to open source image {input_path.name}: {e}")
        return False

    for attempt in range(1, max_retries + 1):
        try:
            logger.info(
                f"Sending style transfer request for {input_path.name} (attempt {attempt}/{max_retries})..."
            )

            response = client.models.generate_content(
                model="gemini-3.1-flash-image-preview",
                contents=[
                    reference_image,
                    input_image,
                    (
                        "CONTEXT: This image is being generated for a TV screen background. We require a matte style and strict visual consistency across all assets.\n"
                        "TASK: Restyle the SECOND image (the source photo) so it visually matches the artistic medium of the FIRST image (the style reference).\n"
                        "STRICT STYLE TRANSFER:\n"
                        "  - Transfer ONLY the color palette, color grading, artistic medium (pencil/watercolor), and surface texture (canvas/paper).\n"
                        "  - CRITICAL: DO NOT copy any objects, subjects, or landscape features from the FIRST image. Specifically, DO NOT include the lake, the forest, the pine trees, or the metal railings in the result.\n"
                        "  - Preserve the subjects, layout, and background of the source photo exactly as they are.\n"
                        "ASPECT RATIO & PROPORTIONS:\n"
                        "  - Output at exactly 16:9 aspect ratio (horizontal landscape) and 4K resolution.\n"
                        "  - CRITICAL: DO NOT stretch, squash, or distort the source photo (no anamorphic stretching). Preserve the original proportions of all people and objects exactly.\n"
                        "  - DEFAULT ACTION: If the source is wide, style it edge-to-edge.\n"
                        "  - FALLBACK ACTION: If the source is narrower than 16:9, maintain its correct proportions in the center and use a graceful artistic bleed (watercolor washes and painterly strokes) to fill the extra horizontal space on the sides. The result must feel like a natural artistic vignette on a 16:9 canvas.\n"
                        "  - DO NOT invent or hallucinate new geometric objects (windows, architecture, cars) to fill gaps.\n"
                        "FINAL CONSTRAINTS: Do not add text, captions, watermarks, signatures, or borders."
                    ),
                ],
                config=types.GenerateContentConfig(
                    response_modalities=["IMAGE"],
                    image_config=types.ImageConfig(
                        image_size="4K", aspect_ratio="16:9"
                    ),
                    http_options={"timeout": 120000},  # 120 seconds timeout
                ),
            )

            # Save the generated image
            if (
                response
                and response.candidates
                and response.candidates[0].content.parts
            ):
                for part in response.candidates[0].content.parts:
                    if part.inline_data:
                        with open(output_path, "wb") as f:
                            f.write(part.inline_data.data)
                        return True

            logger.error(
                f"No image data returned from API for {input_path.name}"
            )
            return False

        except APIError as e:
            is_rate_limit = (
                getattr(e, "code", None) == 429
                or "429" in str(e)
                or "quota" in str(e).lower()
                or "exhausted" in str(e).lower()
            )
            if is_rate_limit and attempt < max_retries:
                sleep_time = backoff_factor * attempt
                logger.warning(
                    f"Rate limit hit (429) for {input_path.name}. "
                    f"Retrying in {sleep_time} seconds..."
                )
                time.sleep(sleep_time)
            else:
                logger.error(f"API Error processing {input_path.name}: {e}")
                return False
        except Exception as e:
            logger.error(f"Unexpected error processing {input_path.name}: {e}")
            return False

    return False


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Image Style Transfer CLI using Gemini API"
    )
    parser.add_argument(
        "-i",
        "--input",
        type=str,
        default="input",
        help="Directory containing input images (or a path to a single image)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default="output",
        help="Directory where restyled images will be saved",
    )
    parser.add_argument(
        "-r",
        "--reference",
        type=str,
        default="reference",
        help="Path to style reference folder (or direct path to reference file)",
    )
    parser.add_argument(
        "-t",
        "--run-type",
        type=str,
        choices=["single", "full"],
        help="Run mode: 'single' image or 'full' folder processing",
    )

    args = parser.parse_args()

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )

    cwd = Path.cwd()

    # Resolve reference path (can be file or directory)
    reference_path = Path(args.reference)
    if not reference_path.is_absolute():
        if not reference_path.exists():
            reference_path = cwd / args.reference
            if not reference_path.exists():
                # Check package folder fallback
                reference_path = (
                    Path(__file__).parent.parent.parent / args.reference
                )
                if not reference_path.exists():
                    reference_path = (
                        cwd / args.reference
                    )  # Default fallback

    # Resolve output directory
    output_dir = Path(args.output)
    if not output_dir.is_absolute():
        output_dir = cwd / args.output

    log_file_path = output_dir / "processing_log.txt"

    # Create output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)

    # Initialize Gemini client
    try:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            logger.warning("GEMINI_API_KEY environment variable is not set.")
            api_key = input("Please enter your Gemini API Key: ").strip()
            if api_key:
                # Save to .env file in CWD
                with open(cwd / ".env", "a") as f:
                    f.write(f"\nGEMINI_API_KEY={api_key}\n")
                os.environ["GEMINI_API_KEY"] = api_key
            else:
                logger.error("Gemini API key is required to run the script.")
                return

        client = genai.Client(api_key=api_key)
    except Exception as e:
        logger.error(f"Failed to initialize Gemini client. Error: {e}")
        return

    # Load style reference image
    reference_image_file = None
    image_extensions = {".jpg", ".jpeg", ".png", ".webp", ".heic"}

    if reference_path.exists() and reference_path.is_dir():
        # Scan folder for any image file
        image_files = sorted([
            f for f in reference_path.iterdir()
            if f.is_file() and f.suffix.lower() in image_extensions
        ])
        if len(image_files) == 0:
            logger.error(f"No image files found in reference folder: {reference_path}")
            return
        elif len(image_files) > 1:
            logger.warning(
                f"Multiple images found in reference folder. "
                f"Using the first one: {image_files[0].name}"
            )
        reference_image_file = image_files[0]
    elif reference_path.exists() and reference_path.is_file():
        reference_image_file = reference_path
    else:
        logger.error(f"Reference image path not found: {reference_path}")
        return

    try:
        logger.info(f"Using style reference image: {reference_image_file.name}")
        reference_image = Image.open(reference_image_file)
    except Exception as e:
        logger.error(
            f"Failed to load reference image from {reference_image_file}: {e}"
        )
        return

    # Determine files to process
    input_path = Path(args.input)
    if not input_path.is_absolute():
        input_path = cwd / args.input
        if not input_path.exists():
            # Check package folder fallback
            pkg_fallback = Path(__file__).parent.parent.parent / args.input
            if pkg_fallback.exists():
                input_path = pkg_fallback

    if not input_path.exists():
        logger.error(f"Input path does not exist: {input_path}")
        return

    image_extensions = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
    run_type = args.run_type

    if not run_type:
        if input_path.is_file():
            run_type = "single"
        else:
            run_type = (
                input(
                    "\nIs this a single-image run or a full-folder run? (Enter 'single' or 'full'): "
                )
                .strip()
                .lower()
            )
            if run_type not in ["single", "full"]:
                logger.error("Invalid choice. Exiting.")
                return

    if run_type == "single":
        if input_path.is_file():
            files_to_process = [input_path]
        else:
            single_path_str = (
                input("Please enter the full file path of the input image: ")
                .strip()
                .strip('"')
                .strip("'")
            )
            single_path = Path(single_path_str)
            if not single_path.exists() or not single_path.is_file():
                logger.error(f"File not found at {single_path}")
                return
            files_to_process = [single_path]
    else:
        if input_path.is_file():
            logger.error(
                f"Run type is 'full' but input path is a file: {input_path}"
            )
            return
        logger.info(f"Starting full-folder run on {input_path}")
        files_to_process = sorted(
            [f for f in input_path.iterdir() if f.suffix.lower() in image_extensions]
        )

    total_files = len(files_to_process)
    if total_files == 0:
        logger.info("No matching image files found to process.")
        return

    with open(log_file_path, "a") as log_file:
        for index, file_path in enumerate(files_to_process, 1):
            output_path = output_dir / f"styled_{file_path.stem}.png"

            if output_path.exists():
                logger.info(
                    f"Skipping {file_path.name} ({index}/{total_files}) - already exists in output folder."
                )
                continue

            logger.info(f"Processing ({index}/{total_files}): {file_path.name}")
            start_time = datetime.now()

            success = style_image(client, reference_image, file_path, output_path)

            duration = (datetime.now() - start_time).total_seconds()
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            if success:
                log_msg = f"[{timestamp}] [{index}/{total_files}] SUCCESS: {file_path.name} -> {output_path.name} (Took {duration:.1f}s)\n"
                logger.info(
                    f"SUCCESS: {file_path.name} -> {output_path.name} (Took {duration:.1f}s)"
                )
            else:
                log_msg = f"[{timestamp}] [{index}/{total_files}] ERROR: Failed to process {file_path.name} (Took {duration:.1f}s)\n"
                logger.error(
                    f"ERROR: Failed to process {file_path.name} (Took {duration:.1f}s)"
                )

            log_file.write(log_msg)
            log_file.flush()


if __name__ == "__main__":
    main()
