"""Public (whitelisted) API surface for the Ilmak AI Mini MVP.

This is the thin controller layer the frontend talks to. It performs
validation and delegates all real work to the AI service layer. No AI logic
and no provider details live here.
"""

import frappe
from frappe import _

from ilmak_ai.ai.service import summarize_lesson


@frappe.whitelist()
def generate_summary(lesson: str) -> dict:
	"""Generate an AI summary for a Lesson.

	Called from the Lesson form's "Generate Summary" button.

	Args:
		lesson: The name (id) of the Lesson document.

	Returns:
		dict with keys: status, summary, provider, log, error.
	"""
	if not lesson:
		frappe.throw(_("A Lesson reference is required."))

	if not frappe.db.exists("Lesson", lesson):
		frappe.throw(_("Lesson {0} was not found.").format(lesson))

	# Delegate everything (provider selection, generation, logging, saving)
	# to the service layer. Kept deliberately small.
	return summarize_lesson(lesson)
