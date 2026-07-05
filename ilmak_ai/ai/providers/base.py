"""Abstract AI provider interface.

This module is intentionally free of any Frappe imports so that providers
can be unit-tested in isolation, without a running Frappe site.
"""

from __future__ import annotations

import abc


class AIProvider(abc.ABC):
	"""Base class every AI provider must implement.

	A provider is a thin adapter around a single capability used by this demo:
	turning a block of lesson text into a short summary. Keeping the surface
	area this small is deliberate — the Mini MVP only needs one operation.
	"""

	#: Human-readable provider name, stored on the AI Log ("Mock" / "OpenAI").
	name: str = "Base"

	@abc.abstractmethod
	def summarize(self, text: str) -> str:
		"""Return a summary string for ``text``.

		Implementations should raise an exception on failure so the calling
		service layer can record a "Failed" AI Log entry.
		"""
		raise NotImplementedError
