
from io import BytesIO
from pathlib import Path
import shutil

import fitz
import pytesseract
from PIL import Image, ImageOps


# Tesseract installation path on Windows
# Use Tesseract from PATH; fall back to the default Windows install location.
_WINDOWS_TESSERACT = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

if shutil.which("tesseract") is None and Path(_WINDOWS_TESSERACT).exists():
    pytesseract.pytesseract.tesseract_cmd = _WINDOWS_TESSERACT

def extract_text_from_upload(filename, file_bytes):

    extension = Path(filename).suffix.lower()

    # OCR for image files
    if extension in [".png", ".jpg", ".jpeg"]:

        image = Image.open(BytesIO(file_bytes))
        image = ImageOps.exif_transpose(image)
        image = image.convert("RGB")

        text = pytesseract.image_to_string(
            image,
            config="--psm 6"
        )

        return text.strip()

    # Text extraction and OCR for PDF
    elif extension == ".pdf":

        extracted_text = []

        pdf = fitz.open(
            stream=file_bytes,
            filetype="pdf"
        )

        for page_number, page in enumerate(pdf, start=1):

            # First try normal PDF text extraction
            text = page.get_text("text").strip()

            # If scanned PDF, use OCR
            if len(text) < 30:

                pix = page.get_pixmap(
                    matrix=fitz.Matrix(2, 2)
                )

                image = Image.open(
                    BytesIO(pix.tobytes("png"))
                )

                text = pytesseract.image_to_string(
                    image,
                    config="--psm 6"
                ).strip()

            if text:
                extracted_text.append(
                    f"Page {page_number}\n{text}"
                )

        pdf.close()

        return "\n\n".join(extracted_text)

    else:
        raise ValueError(
            "Only PDF, PNG, JPG and JPEG files are supported."
        )
