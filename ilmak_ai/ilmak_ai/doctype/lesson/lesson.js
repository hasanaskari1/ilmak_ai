// Copyright (c) 2026, Ilmak AI Demo and contributors
// For license information, please see license.txt

frappe.ui.form.on("Lesson", {
	refresh(frm) {
		// Only offer generation on saved lessons (we need a name to reference).
		if (frm.is_new()) {
			return;
		}

		frm
			.add_custom_button(__("Generate Summary"), () => generate_summary(frm))
			.addClass("btn-primary");
	},
});

function generate_summary(frm) {
	// Loading state — freeze the form with a message while the AI runs.
	frappe.dom.freeze(__("Generating AI summary…"));

	frappe.call({
		method: "ilmak_ai.api.generate_summary",
		args: { lesson: frm.doc.name },
		callback: (r) => {
			frappe.dom.unfreeze();

			const res = r.message || {};
			if (res.status === "Success") {
				// The backend already saved ai_summary; reload to display it.
				frm.reload_doc();
				frappe.show_alert(
					{
						message: __("Summary generated via {0} provider.", [res.provider]),
						indicator: "green",
					},
					5
				);
			} else {
				frappe.msgprint({
					title: __("Summary Failed"),
					message: res.error || __("The AI request could not be completed."),
					indicator: "red",
				});
			}
		},
		error: () => {
			// Network / server error path.
			frappe.dom.unfreeze();
			frappe.msgprint({
				title: __("Request Failed"),
				message: __("Could not reach the backend to generate the summary."),
				indicator: "red",
			});
		},
	});
}
