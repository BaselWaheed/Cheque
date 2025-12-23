// Copyright (c) 2024, Eg Basel Waheed and contributors
// For license information, please see license.txt

frappe.ui.form.on('Payable Cheque', {
	refresh: function(frm) {
		frm.disable_save();

	}
});
