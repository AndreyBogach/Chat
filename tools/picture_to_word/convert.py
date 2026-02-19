import argparse
import os
from typing import List

from docx import Document
from docx.shared import Inches
from PIL import Image, ImageOps
import pytesseract


def _paragraphs_from_text(text: str) -> List[str]:
    lines = (text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    return [line.rstrip() for line in lines]


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert an image to a Word document (.docx) using OCR.")
    parser.add_argument("--input", required=True, help="Path to input image (jpg/png/etc).")
    parser.add_argument("--output", required=True, help="Path to output .docx file.")
    parser.add_argument("--lang", default="ukr+eng", help="Tesseract language(s), e.g. 'ukr+eng' or 'eng'.")
    parser.add_argument("--psm", type=int, default=6, help="Tesseract page segmentation mode (PSM). Default: 6.")
    parser.add_argument("--include-image", action="store_true", help="Embed the input image in the .docx.")
    parser.add_argument("--max-image-width-in", type=float, default=6.5, help="Max embedded image width in inches.")
    args = parser.parse_args()

    in_path = os.path.abspath(args.input)
    out_path = os.path.abspath(args.output)

    if not os.path.exists(in_path):
        raise SystemExit(f"Input not found: {in_path}")
    if not out_path.lower().endswith(".docx"):
        raise SystemExit("Output must end with .docx")

    image = Image.open(in_path)
    image = ImageOps.exif_transpose(image)  # respect camera rotation

    config = f"--psm {args.psm}"
    text = pytesseract.image_to_string(image, lang=args.lang, config=config)

    doc = Document()
    doc.add_heading("Picture to Word (OCR)", level=1)

    if args.include_image:
        # python-docx only supports adding by path, so reuse the input path
        doc.add_paragraph("Source image:")
        doc.add_picture(in_path, width=Inches(args.max_image_width_in))
        doc.add_paragraph("")

    doc.add_paragraph("Extracted text:")
    for line in _paragraphs_from_text(text):
        doc.add_paragraph(line)

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    doc.save(out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

