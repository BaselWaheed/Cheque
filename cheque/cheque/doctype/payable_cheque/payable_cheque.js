// Copyright (c) 2024, Eg Basel Waheed and contributors
// For license information, please see license.txt

frappe.ui.form.on('Payable Cheque', {
	refresh: function(frm) {
		frm.disable_save();

	},
	// before_workflow_action(frm) {
	// 	frappe.prompt([
	// 		{
	// 			label: 'Cheque Date',
	// 			fieldname: 'cheque_date',
	// 			fieldtype: 'Date',
	// 			reqd : 1
	// 		},
	// 	], (values) => {
	// 		// console.log(values.first_name, values.last_name);

	// 		return values
	// 	})

		
	// }
});
