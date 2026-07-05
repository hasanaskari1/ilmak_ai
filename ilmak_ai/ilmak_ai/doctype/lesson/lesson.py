# Copyright (c) 2026, Ilmak AI Demo and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class Lesson(Document):
	"""A simple educational lesson.

	Holds the source content and the AI-generated summary. All AI logic lives
	in ilmak_ai.ai.service / ilmak_ai.api — this controller stays thin.
	"""

	pass
