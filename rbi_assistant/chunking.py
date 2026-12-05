from __future__ import annotations
import re
from dataclasses import dataclass


@dataclass
class Chunk:
    doc_id: str
    section: str   # e.g. "para 58" (RBI directions number their paragraphs continuously)
    text: str      # begins with a "[Chapter > Heading]" context line, so it is embedded too
    title: str = ""

    @property
    def chunk_id(self) -> str:
        return f"{self.doc_id}::{self.section}"


_CHAPTER = re.compile(r"^\s*Chapter\s*[-–]?\s*([IVXLC]+)\s*[-–:—]\s*(\S.*?)\s*$", re.I)
_SUBHEAD = re.compile(r"^\s*([A-Z])\.\s+([A-Za-z][^.]{2,110}?)\s*$")
_PARA = re.compile(r"^\s*(\d{1,3})\.\s+\S")
_PAGE_NO = re.compile(r"^\s*\d{1,3}\s*$")


def _is_toc(line: str) -> bool:
    return "....." in line


def chunk_document(doc_id: str, text: str, max_chars: int = 1400) -> list:
    """Split RBI-style directions into numbered paragraphs, labelled 'para N'.

    A line starting 'N.' opens a new paragraph only if N is the next expected number (or skips
    ahead a few), so restarting sub-lists and notes stay inside their paragraph. The current
    chapter and lettered sub-heading are carried as context into every chunk."""
    chapter, subhead = "", ""
    last = 0
    label = "preamble"
    cur, blocks = [], []   # blocks: (label, title, text)
    title_at_start = ""

    def flush():
        body = "\n".join(cur).strip()
        if body:
            blocks.append((label, title_at_start, body))

    for line in text.splitlines():
        if _PAGE_NO.match(line) or not line.strip():
            continue
        if _is_toc(line):
            continue
        m = _CHAPTER.match(line)
        if m and len(line) < 120:
            chapter, subhead = f"Chapter {m.group(1).upper()} - {m.group(2)}", ""
            continue
        s = _SUBHEAD.match(line)
        if s and not _PARA.match(line):
            subhead = f"{s.group(1)}. {s.group(2)}"
            continue
        p = _PARA.match(line)
        if p and last < int(p.group(1)) <= last + 5:
            flush()
            last = int(p.group(1))
            label = f"para {last}"
            title_at_start = " > ".join(x for x in (chapter, subhead) if x)
            cur = [line.strip()]
            continue
        cur.append(line.strip())
    flush()

    chunks, seen = [], {}
    for lab, title, body in blocks:
        for i in range(0, len(body), max_chars):
            piece = body[i:i + max_chars]
            n = seen.get(lab, 0)
            seen[lab] = n + 1
            section = lab if n == 0 else f"{lab} ({n + 1})"
            head = f"[{title}]\n" if title else ""
            chunks.append(Chunk(doc_id, section, head + piece, title))
    return chunks
