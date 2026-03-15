import os
from typing import Optional
from parsers import (
    PDFParser, DOCXParser, HTMLParser,
    TXTParser, CSVParser, JSONParser,
    ParsedDocument
)

EXTENSION_MAP = {
    ".pdf":  PDFParser,
    ".docx": DOCXParser,
    ".html": HTMLParser,
    ".htm":  HTMLParser,
    ".txt":  TXTParser,
    ".csv":  CSVParser,
    ".json": JSONParser,
}


def get_parser(file_path: str):
    ext = os.path.splitext(file_path)[1].lower()
    parser_cls = EXTENSION_MAP.get(ext)
    if not parser_cls:
        raise ValueError(
            f"Unsupported file type: '{ext}'. "
            f"Supported: {', '.join(EXTENSION_MAP.keys())}"
        )
    return parser_cls()


def parse_file(file_path: str) -> ParsedDocument:
    """Parse a file and return a ParsedDocument."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    parser = get_parser(file_path)
    return parser.parse(file_path)