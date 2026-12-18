
from io import BytesIO

import pytesseract
from PIL import Image, ImageOps, UnidentifiedImageError


TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Configure the installed Tesseract executable.
pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

MAX_IMAGE_PIXELS = 25_000_000
SUPPORTED_FORMATS = {"JPEG", "PNG"}


class ImageExtractionError(Exception):
    pass


def extract_image_text(image_bytes: bytes) -> dict:
    """
    Extract text from a JPG, JPEG or PNG image using Tesseract OCR.
    """

    if not image_bytes:
        raise ImageExtractionError("The uploaded image is empty.")

    try:
        with Image.open(BytesIO(image_bytes)) as source:
            if source.format not in SUPPORTED_FORMATS:
                raise ImageExtractionError(
                    "Only JPG, JPEG and PNG images are supported."
                )

            width, height = source.size

            if width * height > MAX_IMAGE_PIXELS:
                raise ImageExtractionError(
                    "Image dimensions are too large. Please upload a smaller image."
                )

            source.verify()

        with Image.open(BytesIO(image_bytes)) as source:
            image = ImageOps.exif_transpose(source)
            image = image.convert("RGB")

            # Improve text readability before OCR.
            image = ImageOps.grayscale(image)
            image = ImageOps.autocontrast(image)

            if image.width < 1600:
                scale = 1600 / image.width
                image = image.resize(
                    (
                        1600,
                        int(image.height * scale)
                    ),
                    Image.Resampling.LANCZOS
                )

            extracted_text = pytesseract.image_to_string(
                image,
                lang="eng",
                config="--oem 3 --psm 6"
            ).strip()

            if not extracted_text:
                raise ImageExtractionError(
                    "No readable text found. Please upload a clearer result image."
                )

            return {
                "text": extracted_text,
                "page_count": 1,
                "character_count": len(extracted_text),
            }

    except ImageExtractionError:
        raise

    except UnidentifiedImageError as exc:
        raise ImageExtractionError(
            "Invalid image. Please upload a valid JPG, JPEG or PNG file."
        ) from exc

    except pytesseract.TesseractNotFoundError as exc:
        raise ImageExtractionError(
            "Tesseract OCR was not found. Check its installation path."
        ) from exc

    except Exception as exc:
        raise ImageExtractionError(
            "Unable to extract text from this image."
        ) from exc
