"""Mock AI provider.

Returns a deterministic, predictable summary without any external API call.
This lets the whole end-to-end flow be demonstrated and tested with no paid
API key. It has no Frappe dependency and can be imported/tested standalone.
"""

from __future__ import annotations

import re

from ilmak_ai.ai.providers.base import AIProvider

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


class MockProvider(AIProvider):
	name = "Mock"

	def __init__(self, max_sentences: int = 2):
		self.max_sentences = max_sentences

	def summarize(self, text: str) -> str:
		text = (text or "").strip()
		if not text:
			return "[MOCK AI] No lesson content was provided to summarize."

		words = text.split()
		word_count = len(words)

		# Simple, deterministic extractive summary: the first couple of
		# sentences act as the "summary". This is intentionally naive — the
		# point is a predictable result for testing, not real NLP.
		sentences = [s.strip() for s in _SENTENCE_SPLIT.split(text) if s.strip()]
		lead = " ".join(sentences[: self.max_sentences]) if sentences else text[:200]

		return (
			f"[MOCK AI] Summary ({word_count} words condensed): {lead}"
		)
