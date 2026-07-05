"""AI service / orchestration layer.

This is the single place that ties together:
  * configuration resolution (which provider, which key)
  * calling the chosen provider
  * persisting the result on the Lesson
  * writing an AI Log record for every attempt (success OR failure)

Controllers/whitelisted API methods should call :func:`summarize_lesson` and
never talk to providers directly. Providers never talk to Frappe directly.
"""

from __future__ import annotations

import os

import frappe
from frappe.utils import now_datetime, strip_html_tags

from ilmak_ai.ai.providers.mock import MockProvider
from ilmak_ai.ai.providers.openai_provider import OpenAIProvider

# Keep stored request/response snippets bounded so logs stay readable.
_MAX_SNIPPET = 5000


def _resolve_api_key(settings) -> str:
	"""Resolve the OpenAI key without ever hardcoding it in source.

	Priority: Settings DocType (encrypted Password) -> environment variable ->
	site_config.json (frappe.conf). Returns "" if none configured.
	"""
	key = ""
	try:
		key = settings.get_password("openai_api_key") or ""
	except Exception:
		key = ""
	return key or os.environ.get("OPENAI_API_KEY") or frappe.conf.get("openai_api_key") or ""


def get_provider():
	"""Return a configured provider instance and the mode label to log.

	Falls back to the Mock provider whenever OpenAI is selected but no key is
	available, so the demo never hard-fails for a missing secret.
	"""
	settings = frappe.get_single("Ilmak AI Settings")
	choice = (getattr(settings, "ai_provider", None) or "Mock").strip()

	if choice == "OpenAI":
		api_key = _resolve_api_key(settings)
		if api_key:
			return OpenAIProvider(
				api_key=api_key,
				model=getattr(settings, "openai_model", None),
				base_url=getattr(settings, "openai_base_url", None),
			)
		# Selected OpenAI but no key -> degrade gracefully to Mock.
		frappe.logger("ilmak_ai").info(
			"OpenAI selected but no API key found; falling back to Mock provider."
		)
		return MockProvider()

	return MockProvider()


def _create_ai_log(lesson_name, operation, source_content, response, provider, status, error=None):
	log = frappe.get_doc(
		{
			"doctype": "AI Log",
			"lesson": lesson_name,
			"operation": operation,
			"source_content": (source_content or "")[:_MAX_SNIPPET],
			"response": (response or "")[:_MAX_SNIPPET],
			"provider": provider,
			"status": status,
			"error_message": (error or "")[:_MAX_SNIPPET] if error else None,
			"request_timestamp": now_datetime(),
		}
	)
	# ignore_permissions so the flow works for any user allowed to run it.
	log.insert(ignore_permissions=True)
	return log.name


def summarize_lesson(lesson_name: str) -> dict:
	"""Generate, persist and log a summary for the given Lesson.

	Always returns a structured dict and always writes an AI Log row. Never
	raises for an AI failure — the failure is captured in the log and result.
	"""
	lesson = frappe.get_doc("Lesson", lesson_name)
	# Lesson Content is a rich-text field; strip HTML before summarizing.
	content = strip_html_tags(lesson.lesson_content or "").strip()

	provider = get_provider()
	provider_name = provider.name

	if not content:
		error = "Lesson has no content to summarize."
		log_name = _create_ai_log(
			lesson_name, "summarize", content, "", provider_name, "Failed", error
		)
		return {
			"status": "Failed",
			"summary": None,
			"provider": provider_name,
			"log": log_name,
			"error": error,
		}

	try:
		summary = provider.summarize(content)
	except Exception as exc:  # provider / network / API failure
		error = f"{type(exc).__name__}: {exc}"
		frappe.log_error(frappe.get_traceback(), "Ilmak AI: summarize_lesson failed")
		log_name = _create_ai_log(
			lesson_name, "summarize", content, "", provider_name, "Failed", error
		)
		return {
			"status": "Failed",
			"summary": None,
			"provider": provider_name,
			"log": log_name,
			"error": error,
		}

	# Persist the summary on the Lesson so the UI can just reload the doc.
	lesson.db_set("ai_summary", summary, update_modified=True)

	log_name = _create_ai_log(
		lesson_name, "summarize", content, summary, provider_name, "Success"
	)

	return {
		"status": "Success",
		"summary": summary,
		"provider": provider_name,
		"log": log_name,
		"error": None,
	}
