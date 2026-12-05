from __future__ import annotations
import os

MODEL = os.getenv("RBI_MODEL", "claude-sonnet-5-5")
MAX_STEPS = int(os.getenv("RBI_MAX_STEPS", "6"))          # hard cap on agent loop iterations
MAX_TOKENS_BUDGET = int(os.getenv("RBI_MAX_TOKENS", "20000"))  # total in+out tokens per question
TOP_K = int(os.getenv("RBI_TOP_K", "4"))
CHROMA_PATH = os.getenv("RBI_CHROMA_PATH", ".chroma")
LOG_PATH = os.getenv("RBI_LOG_PATH", "logs/agent.jsonl")
MIN_SCORE = float(os.getenv("RBI_MIN_SCORE", "0.2"))      # below this a hit counts as "not relevant"
