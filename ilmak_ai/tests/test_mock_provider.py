"""Standalone unit tests for the Mock AI provider.

These tests require NO running Frappe site and NO API key — they import the
provider directly. Run from the app root (the directory containing the inner
``ilmak_ai`` package):

    python -m unittest ilmak_ai.tests.test_mock_provider
"""

import unittest

from ilmak_ai.ai.providers.mock import MockProvider


class TestMockProvider(unittest.TestCase):
	def setUp(self):
		self.provider = MockProvider()

	def test_name_is_mock(self):
		self.assertEqual(self.provider.name, "Mock")

	def test_returns_predictable_prefix(self):
		out = self.provider.summarize("The sky is blue. Grass is green. Water is wet.")
		self.assertTrue(out.startswith("[MOCK AI]"), out)

	def test_is_deterministic(self):
		text = "One two three. Four five six. Seven eight nine."
		self.assertEqual(self.provider.summarize(text), self.provider.summarize(text))

	def test_includes_word_count(self):
		out = self.provider.summarize("alpha beta gamma delta")
		self.assertIn("4 words", out)

	def test_uses_lead_sentences(self):
		out = self.provider.summarize("First sentence here. Second one now. Third ignored.")
		self.assertIn("First sentence here.", out)
		self.assertIn("Second one now.", out)
		self.assertNotIn("Third ignored", out)

	def test_empty_content(self):
		out = self.provider.summarize("")
		self.assertIn("No lesson content", out)


if __name__ == "__main__":
	unittest.main()
