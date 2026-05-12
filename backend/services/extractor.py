from abc import ABC, abstractmethod


class BaseExtractor(ABC):
    @abstractmethod
    def extract(self, file_path: str) -> str:
        pass


class TextExtractor(BaseExtractor):
    def extract(self, file_path: str) -> str:
        with open(file_path, encoding="utf-8", errors="ignore") as f:
            return f.read()


class PDFExtractor(BaseExtractor):
    def extract(self, file_path: str) -> str:
        import pdfplumber

        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        if not text.strip():
            text = self._ocr_fallback(file_path)
        return text

    def _ocr_fallback(self, file_path: str) -> str:
        import pytesseract
        from pdf2image import convert_from_path

        try:
            images = convert_from_path(file_path)
        except Exception:
            raise RuntimeError(
                "This PDF contains no selectable text (image-based/scanned). "
                "OCR fallback requires Poppler — install it and add it to PATH. "
                "Windows: download from github.com/oschwartz10612/poppler-windows, "
                "or run: choco install poppler"
            )
        return "\n".join(pytesseract.image_to_string(img) for img in images)


class DOCXExtractor(BaseExtractor):
    def extract(self, file_path: str) -> str:
        from docx import Document

        doc = Document(file_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)


def get_extractor(file_extension: str) -> BaseExtractor:
    extractors = {
        ".pdf": PDFExtractor,
        ".docx": DOCXExtractor,
        ".txt": TextExtractor,
        ".md": TextExtractor,
    }
    extractor_class = extractors.get(file_extension.lower())
    if not extractor_class:
        raise ValueError(f"Unsupported file type: {file_extension}")
    return extractor_class()
