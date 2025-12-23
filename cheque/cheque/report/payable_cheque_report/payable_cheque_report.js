// Copyright (c) 2024, Eg Basel Waheed and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Payable Cheque Report"] = {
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
				{ "value": "Cheque Deducted", "label": __("Cheque Deducted") },
				{ "value": "Cheque Issued", "label": __("Cheque Issued") },
				{ "value": "Cheque Cancelled", "label": __("Cheque Cancelled") },
			],
		},
		{
			"fieldname": "party_type",
			"label": __("Party Type"),
			"fieldtype": "Link",
			"options": "DocType",
			"default": "Supplier",
			get_query: function() {
				return {
					filters: {
						"name": ["in" , ["Supplier","Customer"]]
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
		else if (column.fieldname == "workflow_state" && data && data.workflow_state ==  'Cheque Issued') {
			value = "<span style='color:green;font-weight:bold'>" + value + "</span>";
		}
		else if (column.fieldname == "workflow_state" && data && data.workflow_state ==  'Cheque Deducted') {
			value = "<span style='color:blue;font-weight:bold'>" + value + "</span>";
		}
		return value;
	}
};

