"""Post-install setup: seed default settings and a sample Lesson.

Runs automatically via the ``after_install`` hook. Also safe to re-run
manually (idempotent) with:

    bench --site <site> execute ilmak_ai.install.after_install
"""

import frappe

SAMPLE_LESSON_TITLE = "Introduction to Photosynthesis"

SAMPLE_LESSON_CONTENT = (
	"<p>Photosynthesis is the process by which green plants, algae, and some "
	"bacteria convert light energy into chemical energy stored in glucose. It "
	"takes place mainly in the leaves, inside specialized structures called "
	"chloroplasts, which contain the green pigment chlorophyll.</p>"
	"<p>During photosynthesis, plants take in carbon dioxide from the air "
	"through tiny pores called stomata, and absorb water from the soil through "
	"their roots. Using energy captured from sunlight, they combine carbon "
	"dioxide and water to produce glucose and release oxygen as a by-product. "
	"This reaction can be summarized as: six molecules of carbon dioxide plus "
	"six molecules of water, in the presence of light, yield one molecule of "
	"glucose and six molecules of oxygen.</p>"
	"<p>Photosynthesis is essential to life on Earth. It is the primary source "
	"of the oxygen we breathe, and it forms the base of nearly every food "
	"chain, since the glucose produced fuels the plant and, in turn, the "
	"animals that eat plants. Understanding photosynthesis helps explain how "
	"energy flows through ecosystems and why plants are vital to a healthy "
	"planet.</p>"
)


def after_install():
	_ensure_settings()
	_ensure_sample_lesson()
	frappe.db.commit()


def _ensure_settings():
	settings = frappe.get_single("Ilmak AI Settings")
	if not settings.ai_provider:
		settings.ai_provider = "Mock"
	if not settings.openai_model:
		settings.openai_model = "gpt-4o-mini"
	if not settings.openai_base_url:
		settings.openai_base_url = "https://api.openai.com/v1"
	settings.save(ignore_permissions=True)


def _ensure_sample_lesson():
	if frappe.db.exists("Lesson", SAMPLE_LESSON_TITLE):
		return

	lesson = frappe.get_doc(
		{
			"doctype": "Lesson",
			"lesson_title": SAMPLE_LESSON_TITLE,
			"lesson_content": SAMPLE_LESSON_CONTENT,
		}
	)
	lesson.insert(ignore_permissions=True)
