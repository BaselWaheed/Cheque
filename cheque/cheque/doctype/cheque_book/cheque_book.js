// Copyright (c) 2024, Eg Basel Waheed and contributors
// For license information, please see license.txt

frappe.ui.form.on('Cheque Book', {
	refresh: function(frm) {
		frm.trigger("add_set_query_to_bank_account") ;
	},

	add_set_query_to_bank_account(frm){
		frm.set_query("bank_account" ,(doc) => {
			return {
				filters: {
					"is_group": 0,
					"company": doc.company ,
					"account_type": "Bank"
				}
			};
		})
	},

	validate(frm) {
		frm.trigger("validate_serial_start_and_serial_end");
	},

	validate_serial_start_and_serial_end(frm) {
		if (frm.doc.serial_start > frm.doc.serial_end )
			frappe.throw(title=__ ("Serial"),msg= __("Serial Start Can not Greater Than Serial End"))
	}
});
