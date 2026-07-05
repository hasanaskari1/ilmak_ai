# Copyright (c) 2026, Ilmak AI Demo and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class IlmakAISettings(Document):
	"""Single DocType holding AI provider configuration.

	Secrets (the OpenAI API key) are stored in an encrypted Password field, so
	nothing sensitive lives in source control.
	"""

	pass
