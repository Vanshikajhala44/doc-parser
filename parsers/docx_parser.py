from .base_parser import BaseParser, ParsedDocument


class DOCXParser(BaseParser):
    document_type = "docx"

    def parse(self, file_path: str) -> ParsedDocument:
        try:
            from docx import Document
        except ImportError:
            raise ImportError("Install python-docx: pip install python-docx")

        doc = Document(file_path)

        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]

        table_texts = []
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells if cell.text.strip()
                )
                if row_text:
                    table_texts.append(row_text)

        full_text = "\n".join(paragraphs)
        if table_texts:
            full_text += "\n\n[Tables]\n" + "\n".join(table_texts)

        metadata = self._base_metadata(file_path)
        metadata["paragraph_count"] = len(paragraphs)
        metadata["table_count"] = len(doc.tables)

        return ParsedDocument(text=full_text.strip(), metadata=metadata)