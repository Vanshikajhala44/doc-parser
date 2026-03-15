from .base_parser import BaseParser, ParsedDocument


class PDFParser(BaseParser):
    document_type = "pdf"

    def parse(self, file_path: str) -> ParsedDocument:
        try:
            import fitz
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            page_count = len(doc)
            doc.close()
        except ImportError:
            try:
                import pdfplumber
                with pdfplumber.open(file_path) as pdf:
                    text = "\n".join(
                        page.extract_text() or "" for page in pdf.pages
                    )
                    page_count = len(pdf.pages)
            except ImportError:
                raise ImportError(
                    "Install PyMuPDF or pdfplumber: pip install pymupdf pdfplumber"
                )

        metadata = self._base_metadata(file_path)
        metadata["page_count"] = page_count

        return ParsedDocument(text=text.strip(), metadata=metadata)