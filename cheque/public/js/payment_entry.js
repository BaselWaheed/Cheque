

frappe.ui.form.on("Payment Entry" , {

    async mode_of_payment(frm) {

        if (frm.doc.payment_type == "Pay" && frm.doc.mode_of_payment ) {
            await frappe.db.get_value('Mode of Payment', frm.doc.mode_of_payment , 'custom_is_payable_cheque')
                .then(r => {
                    let custom_is_payable_cheque = r.message.custom_is_payable_cheque ;
                    if ( custom_is_payable_cheque == 1) {
                        frm.set_df_property("custom_cheque_bank_account" , "hidden" , 0) ;
                        frm.set_df_property('custom_cheque_bank_account', 'reqd', 1) ;
                    }else {
                        frm.set_value("custom_cheque_bank_account" , "");
                        frm.set_df_property("custom_cheque_bank_account" , "hidden" , 1) ;
                        frm.set_df_property('custom_cheque_bank_account', 'reqd', 0) ;
                    }

            })
        } else {
            frm.set_value("custom_cheque_bank_account" , "");
            frm.set_df_property("custom_cheque_bank_account" , "hidden" , 1) ;
            frm.set_df_property('custom_cheque_bank_account', 'reqd', 0) ;

        }

    },

    refresh(frm) {
        if ( frm.is_new() ) {
            frm.trigger("remove_values_of_fields");
            frm.trigger("mode_of_payment");
            frm.trigger("set_query_of_bank_account") ;
        }
        frm.trigger("setup_query_of_rejected_cheques");
        toggle_paid_amount(frm);

    },

    remove_values_of_fields(frm) {
        frm.set_value("custom_cheque_bank_account" , "");
        frm.set_value("reference_no" , "");
        frm.set_value("custom_cheque_book" , "");
    },


    custom_cheque_bank_account(frm) {
        if (frm.doc.payment_type == "Pay" && frm.doc.mode_of_payment && frm.doc.custom_cheque_bank_account ){
            frm.call({
                method : "cheque.cheque.doctype.api.get_reference_number_of_cheque",
                args : {
                    mode_of_payment : frm.doc.mode_of_payment ,
                    bank_account : frm.doc.custom_cheque_bank_account ,
                    company : frm.doc.company 
                },
                callback:(r) => {
                    if ( r.message  != 0){
                        frm.set_value("reference_no" , r.message.cheque_reference);
                        // frm.set_df_property('reference_no', 'read_only', 1) ;
                        frm.set_value("custom_cheque_book" , r.message.active_book);
                        // frm.refresh_fields("reference_no" , "custom_cheque_book");
                    }


                },
                error(r) {
                    console.log("Error in get_reference_number_of_cheque");
                }
            })
        }

    },
    set_query_of_bank_account(frm){
		frm.set_query("custom_cheque_bank_account" ,(doc) => {
			return {
				filters: {
					"is_group": 0,
					"company": doc.company ,
					"account_type": "Bank"
				}
			};
		})
    },

    setup_query_of_rejected_cheques(frm) {
        frm.set_query("cheque", "custom_rejected_cheques", () => {
            return {
                query: "cheque.cheque.doctype.api.get_uncollected_cheques",
                filters: {
                    company: frm.doc.company,
                    party: frm.doc.party,
                },
            };
        });
    },

	custom_is_advance(frm) {
		toggle_paid_amount(frm);
	},

})


frappe.ui.form.on("Payment Entry Cheques", {
	amount(frm) {
		set_paid_amount_from_cheques(frm);
	},
	custom_rejected_cheques_add(frm) {
		set_paid_amount_from_cheques(frm);
	},
	custom_rejected_cheques_remove(frm) {
		set_paid_amount_from_cheques(frm);
	},
});


function set_paid_amount_from_cheques(frm) {
	const total = (frm.doc.custom_rejected_cheques || []).reduce(
		(sum, row) => sum + flt(row.amount),
		0
	);
	const rounded = flt(total, precision("paid_amount", frm.doc));

	if (flt(frm.doc.paid_amount) !== rounded) {
		frm.set_value("paid_amount", rounded);
	}
}


function toggle_paid_amount(frm) {
	frm.set_df_property("paid_amount", "read_only", frm.doc.custom_is_advance ? 1 : 0);
}