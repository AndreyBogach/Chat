# Picture → Word (.docx)

Small CLI helper to convert an image to a Word document:

- embeds the original image (optional)
- runs OCR via Tesseract
- writes the extracted text into a `.docx`

## Prerequisites

Install **Tesseract OCR** (and the Ukrainian language pack if needed):

```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr tesseract-ocr-ukr
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r tools/picture_to_word/requirements.txt
```

## Usage

```bash
python3 tools/picture_to_word/convert.py --input /path/to/image.jpg --output out.docx --lang ukr+eng --include-image
```

