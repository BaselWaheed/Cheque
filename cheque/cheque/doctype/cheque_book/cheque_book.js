// Copyright (c) 2024, Eg Basel Waheed and contributors
// For license information, please see license.txt

frappe.ui.form.on('Cheque Book', {
	refresh: function(frm) {
		frm.trigger("add_set_query_to_bank_account") ;
		frm.trigger("add_new_custom_button") ;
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
	number_of_cheques(frm){
		if (frm.doc.serial_start){
			let serial_end = frm.doc.serial_start + frm.doc.number_of_cheques -1;
			frm.set_value("serial_end" , serial_end)
		}
		
	},

	add_new_custom_button(frm){
		if ( frm.doc.docstatus == 1 && frappe.user.has_role("Accounts Manager") == true){
			frm.add_custom_button(__("Update Cheque Number"), function() {
				let d = new frappe.ui.Dialog({
					title: __("Number OF Next Cheque"),
					fields: [
						{
							label: __('Current Number'),
							fieldname: 'current',
							fieldtype: 'Int',
							read_only :1 ,
							default : cur_frm.doc.current + 1
						},
						{
							fieldtype :'Column Break'
						},
						{
							label: __('Number'),
							fieldname: 'number',
							fieldtype: 'Int',
							reqd : 1
						},
					],
					size: 'small', // small, large, extra-large 
					primary_action_label: 'Submit',
					primary_action(values) {
						if ( frm.doc.serial_start <= current_number && current_number <= frm.doc.serial_end ) {
							frm.set_value("current" , values.number - 1);
							frm.save("Update") ;
							d.hide();
						} else {
							frappe.msgprint(__("Number Not Correct"))
						}
					}
            });
				
			d.show();
			}).css({"background-color": "#1366ae", "color": "white"});
		}
	}
	// validate(frm) {
	// 	frm.trigger("validate_serial_start_and_serial_end");
	// },

	// validate_serial_start_and_serial_end(frm) {
	// 	if (frm.doc.serial_start > frm.doc.serial_end )
	// 		frappe.throw(title=__ ("Serial"),msg= __("Serial Start Can not Greater Than Serial End"))
	// }
});
