frappe.listview_settings['Payable Cheque'] = {

	onload: function(listview) {
        console.log(listview)
		if (listview.page.fields_dict.workflow_state) {
			listview.page.fields_dict.workflow_state.get_query = function() {
				return {
					"filters": {
						"name": ["in" , [
                            "Cheque Issued",
                            "Cheque Deducted",
                            "Cheque Cancelled",
                        ]],
					}
				};
			};
		}
	}
};
