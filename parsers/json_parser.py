import json
from .base_parser import BaseParser, ParsedDocument


class JSONParser(BaseParser):
    document_type = "json"

    def _flatten(self, obj, prefix=""):
        lines = []
        if isinstance(obj, dict):
            for k, v in obj.items():
                full_key = f"{prefix}.{k}" if prefix else k
                lines.extend(self._flatten(v, full_key))
        elif isinstance(obj, list):
            for i, item in enumerate(obj):
                full_key = f"{prefix}[{i}]"
                lines.extend(self._flatten(item, full_key))
        else:
            if obj is not None and str(obj).strip():
                lines.append(f"{prefix}: {obj}")
        return lines

    def parse(self, file_path: str) -> ParsedDocument:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            data = json.load(f)

        lines = self._flatten(data)
        text = "\n".join(lines)

        metadata = self._base_metadata(file_path)
        metadata["top_level_keys"] = list(data.keys()) if isinstance(data, dict) else None
        metadata["is_list"] = isinstance(data, list)

        return ParsedDocument(text=text.strip(), metadata=metadata)