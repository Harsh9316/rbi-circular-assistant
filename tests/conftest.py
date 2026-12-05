import os
import sys
from types import SimpleNamespace as NS

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from rbi_assistant.embeddings import HashEmbedder
from rbi_assistant.ingest import ingest_dir
from rbi_assistant.logging_utils import JsonlLogger
from rbi_assistant.store import MemoryStore


@pytest.fixture
def store():
    s = MemoryStore(HashEmbedder())
    ingest_dir("data/sample", s)
    return s


@pytest.fixture
def logger():
    return JsonlLogger("")  # disabled


def text(t):
    return NS(type="text", text=t)


def tool(name, inp, id="t1"):
    return NS(type="tool_use", id=id, name=name, input=inp)


def resp(*blocks):
    return NS(content=list(blocks), usage=NS(input_tokens=100, output_tokens=50))


class FakeLLM:
    """Plays back scripted responses; repeats the last one forever (to test loop limits)."""

    def __init__(self, script):
        self.script, self.i, self.seen = script, 0, []

    def create(self, system, messages, tools):
        self.seen.append(messages)
        r = self.script[min(self.i, len(self.script) - 1)]
        self.i += 1
        return r
