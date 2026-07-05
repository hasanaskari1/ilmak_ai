# Copyright (c) 2026, Ilmak AI Demo and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class AILog(Document):
	"""Audit record for a single AI request.

	One row is created per Generate Summary attempt (success or failure) by
	ilmak_ai.ai.service. This DocType stores data only; it has no behaviour.
	"""

	pass
