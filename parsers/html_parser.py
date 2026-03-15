from .base_parser import BaseParser, ParsedDocument


class HTMLParser(BaseParser):
    document_type = "html"

    def parse(self, file_path: str) -> ParsedDocument:
        try:
            from bs4 import BeautifulSoup
        except ImportError:
            raise ImportError("Install beautifulsoup4: pip install beautifulsoup4")

        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            raw_html = f.read()

        soup = BeautifulSoup(raw_html, "html.parser")

        for tag in soup(["script", "style", "noscript", "head"]):
            tag.decompose()

        text = soup.get_text(separator="\n")
        lines = [line.strip() for line in text.splitlines()]
        text = "\n".join(line for line in lines if line)

        metadata = self._base_metadata(file_path)
        title_tag = soup.find("title")
        metadata["title"] = title_tag.text.strip() if title_tag else None

        return ParsedDocument(text=text, metadata=metadata)