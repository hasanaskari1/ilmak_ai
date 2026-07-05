"""End-to-end integration test for the Generate Summary flow.

Requires a running Frappe site. Run with:

    bench --site <site> run-tests --module ilmak_ai.tests.test_lesson_flow

It exercises the real path: API method -> service -> Mock provider -> AI Log
creation -> summary persisted on the Lesson.
"""

import frappe
from frappe.tests.utils import FrappeTestCase

from ilmak_ai.api import generate_summary


class TestLessonFlow(FrappeTestCase):
	def setUp(self):
		# Force Mock mode so the test never needs an API key or network.
		settings = frappe.get_single("Ilmak AI Settings")
		settings.ai_provider = "Mock"
		settings.save(ignore_permissions=True)

		self.lesson = frappe.get_doc(
			{
				"doctype": "Lesson",
				"lesson_title": "Test Lesson " + frappe.generate_hash(length=6),
				"lesson_content": "<p>Alpha beta gamma. Delta epsilon zeta. Eta theta.</p>",
			}
		).insert(ignore_permissions=True)

	def test_generate_summary_end_to_end(self):
		logs_before = frappe.db.count("AI Log", {"lesson": self.lesson.name})

		result = generate_summary(self.lesson.name)

		# 1. API returns a successful, structured result.
		self.assertEqual(result["status"], "Success")
		self.assertEqual(result["provider"], "Mock")
		self.assertTrue(result["summary"].startswith("[MOCK AI]"))

		# 2. Summary is persisted on the Lesson.
		self.lesson.reload()
		self.assertTrue(self.lesson.ai_summary.startswith("[MOCK AI]"))

		# 3. Exactly one new AI Log row was created, with the right data.
		logs_after = frappe.db.count("AI Log", {"lesson": self.lesson.name})
		self.assertEqual(logs_after, logs_before + 1)

		log = frappe.get_doc("AI Log", result["log"])
		self.assertEqual(log.lesson, self.lesson.name)
		self.assertEqual(log.operation, "summarize")
		self.assertEqual(log.provider, "Mock")
		self.assertEqual(log.status, "Success")
		self.assertTrue(log.response.startswith("[MOCK AI]"))
		self.assertIsNotNone(log.request_timestamp)

	def test_missing_lesson_raises(self):
		with self.assertRaises(frappe.exceptions.ValidationError):
			generate_summary("Nonexistent Lesson XYZ")
