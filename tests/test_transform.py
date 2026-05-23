import pytest
from pathlib import Path
from PIL import Image
from unittest.mock import MagicMock, patch
from google.genai.errors import APIError
from image_style_transfer.transform_images import style_image


def test_style_image_success(tmp_path):
    # Setup temp paths
    input_path = tmp_path / "input.jpg"
    output_path = tmp_path / "output.png"

    # Create a mock input image
    input_path.touch()

    # Mock client and reference image
    mock_client = MagicMock()
    mock_ref = MagicMock(spec=Image.Image)

    # Configure mock API response
    mock_response = MagicMock()
    mock_candidate = MagicMock()
    mock_part = MagicMock()
    mock_part.inline_data.data = b"fake_png_data"
    mock_candidate.content.parts = [mock_part]
    mock_response.candidates = [mock_candidate]
    mock_client.models.generate_content.return_value = mock_response

    with patch("PIL.Image.open") as mock_open:
        mock_img = MagicMock(spec=Image.Image)
        mock_img.mode = "RGB"
        mock_open.return_value = mock_img

        # Run function
        success = style_image(mock_client, mock_ref, input_path, output_path)

        # Verify success and file output
        assert success is True
        assert output_path.exists()
        assert output_path.read_bytes() == b"fake_png_data"
        mock_client.models.generate_content.assert_called_once()


def test_style_image_rate_limit_retry(tmp_path):
    input_path = tmp_path / "input.jpg"
    output_path = tmp_path / "output.png"
    input_path.touch()

    mock_client = MagicMock()
    mock_ref = MagicMock(spec=Image.Image)

    # Prepare APIError for 429
    rate_limit_error = APIError(429, {"message": "Rate limit exceeded"})

    # Prepare success response
    mock_response = MagicMock()
    mock_candidate = MagicMock()
    mock_part = MagicMock()
    mock_part.inline_data.data = b"fake_png_data"
    mock_candidate.content.parts = [mock_part]
    mock_response.candidates = [mock_candidate]

    # Client will raise error first, then succeed
    mock_client.models.generate_content.side_effect = [
        rate_limit_error,
        mock_response,
    ]

    with patch("PIL.Image.open") as mock_open, patch("time.sleep") as mock_sleep:
        mock_img = MagicMock(spec=Image.Image)
        mock_img.mode = "RGB"
        mock_open.return_value = mock_img

        # Run function
        success = style_image(
            mock_client,
            mock_ref,
            input_path,
            output_path,
            max_retries=2,
            backoff_factor=1,
        )

        assert success is True
        assert output_path.exists()
        assert output_path.read_bytes() == b"fake_png_data"
        assert mock_client.models.generate_content.call_count == 2
        mock_sleep.assert_called_once_with(1)
