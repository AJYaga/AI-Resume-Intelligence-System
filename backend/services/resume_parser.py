# backend/services/resume_parser.py

from pdf2image import convert_from_path
import pytesseract
import os
from backend.utils.logger import logger

POPPLER_PATH = r"C:\poppler-26.02.0\Library\bin"

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def pdf_to_images(file_path, dpi=300):
    """
    Converts PDF pages to PIL images using Poppler.
    """
    pages = convert_from_path(file_path, dpi=dpi, poppler_path=POPPLER_PATH)
    return pages

def extract_text_from_pdf_ocr(file_path):
    """
    Extracts full text from a PDF using OCR (Tesseract)
    Works for scanned PDFs or PDFs with icons/fonts.
    """
    pages = pdf_to_images(file_path)
    text = ""
    for page in pages:
        text += pytesseract.image_to_string(page)
    return text