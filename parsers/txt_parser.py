from .base_parser import BaseParser, ParsedDocument


class TXTParser(BaseParser):
    document_type = "txt"

    def parse(self, file_path: str) -> ParsedDocument:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

        metadata = self._base_metadata(file_path)
        metadata["char_count"] = len(text)
        metadata["line_count"] = text.count("\n") + 1

        return ParsedDocument(text=text.strip(), metadata=metadata)