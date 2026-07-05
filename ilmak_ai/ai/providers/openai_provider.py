"""Real AI provider backed by an OpenAI-compatible Chat Completions API.

Kept free of Frappe imports on purpose: it receives its configuration
(api key, model, base url) from the service layer. This keeps secrets out of
source code and keeps the provider independently testable/mockable.
"""

from __future__ import annotations

import requests

from ilmak_ai.ai.providers.base import AIProvider

_SYSTEM_PROMPT = (
	"You are a concise educational assistant. Summarize the given lesson for a "
	"student in 3-4 clear sentences. Focus on the key concepts."
)


class OpenAIProvider(AIProvider):
	name = "OpenAI"

	def __init__(
		self,
		api_key: str,
		model: str = "gpt-4o-mini",
		base_url: str = "https://api.openai.com/v1",
		timeout: int = 30,
	):
		if not api_key:
			raise ValueError("OpenAIProvider requires an api_key")
		self.api_key = api_key
		self.model = model or "gpt-4o-mini"
		self.base_url = (base_url or "https://api.openai.com/v1").rstrip("/")
		self.timeout = timeout

	def summarize(self, text: str) -> str:
		url = f"{self.base_url}/chat/completions"
		payload = {
			"model": self.model,
			"messages": [
				{"role": "system", "content": _SYSTEM_PROMPT},
				{"role": "user", "content": f"Summarize this lesson:\n\n{text}"},
			],
			"temperature": 0.3,
		}
		headers = {
			"Authorization": f"Bearer {self.api_key}",
			"Content-Type": "application/json",
		}

		response = requests.post(url, json=payload, headers=headers, timeout=self.timeout)
		response.raise_for_status()
		data = response.json()
		return data["choices"][0]["message"]["content"].strip()
