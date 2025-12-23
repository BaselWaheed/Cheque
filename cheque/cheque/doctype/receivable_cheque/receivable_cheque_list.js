frappe.listview_settings['Receivable Cheque'] = {

	onload: function(listview) {
		if (listview.page.fields_dict.workflow_state) {
			listview.page.fields_dict.workflow_state.get_query = function() {
				return {
					"filters": {
						"name": ["in" , [
                            "Cheque Received",
                            "Cheque Deposited",
                            "Cheque Collected",
                            "Cheque Returned",
                            "Cheque Rejected",
                            "Cheque Cancelled",
                        ]],
					}
				};
			};
		}
	}
};