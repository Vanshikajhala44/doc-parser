import csv
from .base_parser import BaseParser, ParsedDocument


class CSVParser(BaseParser):
    document_type = "csv"

    def parse(self, file_path: str) -> ParsedDocument:
        rows = []
        headers = []

        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames or []
            for row in reader:
                row_text = ", ".join(
                    f"{k}: {v}" for k, v in row.items() if v and v.strip()
                )
                if row_text:
                    rows.append(row_text)

        text = f"Columns: {', '.join(headers)}\n\n" + "\n".join(rows)

        metadata = self._base_metadata(file_path)
        metadata["row_count"] = len(rows)
        metadata["columns"] = headers

        return ParsedDocument(text=text.strip(), metadata=metadata)