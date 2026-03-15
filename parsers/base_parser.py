from dataclasses import dataclass, field
from typing import Dict, Any
import os


@dataclass
class ParsedDocument:
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self):
        return {
            "text": self.text,
            "metadata": self.metadata
        }


class BaseParser:
    document_type: str = "unknown"

    def parse(self, file_path: str) -> ParsedDocument:
        raise NotImplementedError("Subclasses must implement parse()")

    def _base_metadata(self, file_path: str) -> Dict[str, Any]:
        return {
            "source": os.path.basename(file_path),
            "document_type": self.document_type,
            "file_path": file_path
        }