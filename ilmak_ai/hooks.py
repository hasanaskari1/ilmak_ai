app_name = "ilmak_ai"
app_title = "Ilmak AI"
app_publisher = "Ilmak AI Demo"
app_description = "Ilmak AI – Mini MVP Technical Demo (end-to-end AI summary flow in Frappe)"
app_email = "demo@example.com"
app_license = "MIT"

# Create a demo Lesson and default settings right after the app is installed
# so a reviewer can test the flow immediately.
after_install = "ilmak_ai.install.after_install"

# The Lesson form's client script (ilmak_ai/ilmak_ai/doctype/lesson/lesson.js)
# is auto-loaded by Frappe because it lives next to the DocType, so no
# doctype_js entry is required here.
