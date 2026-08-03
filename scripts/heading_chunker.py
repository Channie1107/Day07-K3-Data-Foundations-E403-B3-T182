"""
Custom chunking strategy for Lab 7 Phase 2 (K3): chunk by Markdown heading/section.

Rationale: the K3 corpus (data/k3_university/*.md) is written as short regulation
documents with clear Markdown headings (##) marking self-contained sections
("Số lượng tín chỉ", "Quy trình mượn", "Nghĩa vụ đóng học phí", ...). Splitting on
character count (FixedSizeChunker) or sentence count (SentenceChunker) can cut a
rule in half or merge two unrelated sections into one chunk. Splitting on heading
boundaries keeps each chunk aligned with one self-contained policy point, which is
exactly the unit a benchmark query usually needs. Oversized sections (rare in this
corpus) fall back to RecursiveChunker so no chunk exceeds max_chunk_size.
"""
from __future__ import annotations

import re

from src.chunking import RecursiveChunker


class HeadingSectionChunker:
    """Split Markdown text into chunks aligned to '#'-style heading sections."""

    _HEADING_RE = re.compile(r"^#{1,6}\s+.+$")

    def __init__(self, max_chunk_size: int = 800) -> None:
        self.max_chunk_size = max_chunk_size
        self._fallback = RecursiveChunker(chunk_size=max_chunk_size)

    def chunk(self, text: str) -> list[str]:
        if not text:
            return []

        lines = text.splitlines()
        sections: list[str] = []
        current: list[str] = []
        for line in lines:
            if self._HEADING_RE.match(line) and current:
                sections.append("\n".join(current).strip())
                current = [line]
            else:
                current.append(line)
        if current:
            sections.append("\n".join(current).strip())

        chunks: list[str] = []
        for section in (s for s in sections if s):
            if len(section) <= self.max_chunk_size:
                chunks.append(section)
            else:
                chunks.extend(self._fallback.chunk(section))
        return chunks
