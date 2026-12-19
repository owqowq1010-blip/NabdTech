"""Arabic/English OCR helpers."""
import io
import os
import pytesseract
from PIL import Image, ImageOps, ImageEnhance, ImageFilter

WINDOWS_TESSERACT = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.isfile(WINDOWS_TESSERACT):
    pytesseract.pytesseract.tesseract_cmd = WINDOWS_TESSERACT


def extract_image_text(source, language="ara+eng", preprocess=True):
    try:
        if isinstance(source, bytes):
            source = io.BytesIO(source)
        with Image.open(source) as original:
            image = ImageOps.exif_transpose(original).convert("L")
            if preprocess:
                image = ImageOps.autocontrast(image)
                image = ImageEnhance.Contrast(image).enhance(1.25)
                image = image.filter(ImageFilter.SHARPEN)
            return pytesseract.image_to_string(image, lang=language, config="--psm 6").strip()
    except pytesseract.TesseractNotFoundError as exc:
        raise RuntimeError("Tesseract غير مثبت أو غير موجود في PATH.") from exc
    except pytesseract.TesseractError as exc:
        raise RuntimeError("تعذر OCR؛ تحقق من تثبيت بيانات ara وeng.") from exc
    except Exception as exc:
        raise RuntimeError(f"تعذر قراءة الصورة: {exc}") from exc
