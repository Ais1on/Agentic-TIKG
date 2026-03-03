from __future__ import annotations

import requests
from bs4 import BeautifulSoup


class DocumentLoader:
    def load_text_from_file(self, path: str) -> str:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def load_text_from_pdf(self, path: str) -> str:
        try:
            import fitz  # type: ignore
        except ImportError as exc:
            raise RuntimeError("PyMuPDF is required for PDF parsing: pip install pymupdf") from exc

        chunks: list[str] = []
        with fitz.open(path) as pdf:
            for page in pdf:
                chunks.append(page.get_text())
        return "\n".join(chunks)

    def load_text_from_url(self, url: str, timeout: int = 15) -> str:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        return "\n".join(p.get_text(" ", strip=True) for p in soup.find_all("p"))
