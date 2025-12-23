// Copyright (c) 2024, Eg Basel Waheed and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Receivable Cheque Report"] = {
	"filters": [
		{
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company"),
		},
		{
			"fieldname": "from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.month_start(),
		},
		{
			"fieldname": "to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.month_end(),
		},
		{
			"fieldname": "workflow_state",
			"label": __("Status"),
			"fieldtype": "Select",
			"options": [
				{ "value": null, "label": __("ALL") },
				{ "value": "Cheque Received", "label": __("Cheque Received") },
				{ "value": "Cheque Deposited", "label": __("Cheque Deposited") },
				{ "value": "Cheque Collected", "label": __("Cheque Collected") },
				{ "value": "Cheque Returned", "label": __("Cheque Returned") },
				{ "value": "Cheque Rejected", "label": __("Cheque Rejected") },
				{ "value": "Cheque Cancelled", "label": __("Cheque Cancelled") },
			],
		},
		{
			"fieldname": "party_type",
			"label": __("Party Type"),
			"fieldtype": "Link",
			"options": "DocType",
			"default": "Customer",
			get_query: function() {
				return {
					filters: {
						"name": ["in" , ["Customer" ,"Supplier"]]
					}
				};
			}
		},
		{
			"fieldname": "party",
			"label": __("Party"),
			"fieldtype": "Dynamic Link",
			"options": "party_type",
		},
		{
			"fieldtype": "Break",
		},
		{
			"fieldname": "paid_amount",
			"label": __("Amount"),
			"fieldtype": "Float",
		},
	] ,
	"formatter": function (value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);

		if (column.fieldname == "workflow_state" && data && data.workflow_state ==  'Cheque Cancelled') {
			value = "<span style='color:red;font-weight:bold'>" + value + "</span>";
		}
		else if (column.fieldname == "workflow_state" && data && data.workflow_state ==  'Cheque Returned') {
			value = "<span style='color:red;font-weight:bold'>" + value + "</span>";
		}
		else if (column.fieldname == "workflow_state" && data && data.workflow_state ==  'Cheque Collected') {
			value = "<span style='color:green;font-weight:bold'>" + value + "</span>";
		}
		else if (column.fieldname == "workflow_state" && data && data.workflow_state ==  'Cheque Deposited') {
			value = "<span style='color:#76448A;font-weight:bold'>" + value + "</span>";
		}
		else if (column.fieldname == "workflow_state" && data && data.workflow_state ==  'Cheque Received') {
			value = "<span style='color:blue;font-weight:bold'>" + value + "</span>";
		}
		else if (column.fieldname == "workflow_state" && data && data.workflow_state ==  'Cheque Rejected') {
			value = "<span style='color:black;font-weight:bold'>" + value + "</span>";
		}


		return value;
	}
};
