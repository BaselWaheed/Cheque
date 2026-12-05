frappe.ui.form.on("Company" , {
    refresh(frm) {
        frm.trigger("setupQuiers");
    },

    setupQuiers(frm) {
        frm.set_query("custom_payable_notes_account" , () => {
            return {
                filters : {"company" : frm.doc.company}
            }
        })
        
        frm.set_query("custom_cheque_under_collection_account" , () => {
            return {
                filters : {"company" : frm.doc.company}
            }
        })

        frm.set_query("custom_receivable_notes_account" , () => {
            return {
                filters : {"company" : frm.doc.company}
            }
        })
    }
})