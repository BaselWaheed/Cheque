



frappe.ui.form.on('Receivable Cheque', {
	refresh: function(frm) {
		if (frm.is_new()) {
			frm.disable_save();
		}
		
		frm.trigger("add_set_query_to_bank_account") ;
		frm.trigger("set_required_fields") ;
		// frm.set_df_property('cheque_date', 'reqd', 1) ;



		// if (frm.doc.workflow_state == "Cheque Received" &&  frm.doc.){

		// }
	},
	mode_of_payment(frm) {
		frm.trigger("set_required_fields") ;
	},
	set_required_fields(frm){
		if (frm.doc.mode_of_payment == "Bank") {
			frm.set_df_property('bank_account', 'reqd', 1) ;
			frm.set_df_property('cash_account', 'reqd', 0) ;
		} else {
			frm.set_df_property('bank_account', 'reqd', 0) ;
			frm.set_df_property('cash_account', 'reqd', 1) ;
		}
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

		if (frm.doc.workflow_state != 'Cheque Received' ){
			frm.set_df_property("bank_account" , "read_only" , 1)
		}
	},
	bef_workflow_action(frm) {
		frappe.prompt([
			{
				label: 'Cheque Date',
				fieldname: 'cheque_date',
				fieldtype: 'Date',
				reqd : 1
			},
		], (values) => {
			console.log(values.first_name, values.last_name);

			return values
		})

		
	}

});
