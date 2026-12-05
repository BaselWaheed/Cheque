frappe.query_reports["Rejected Cheques"] = {
	filters: [
		{
			fieldname: "company",
			label: __("Company"),
			fieldtype: "Link",
			options: "Company",
			default: frappe.defaults.get_user_default("Company"),
			reqd: 1,
		},
		{
			fieldname: "party",
			label: __("Customer"),
			fieldtype: "Link",
			options: "Customer",
		},
		{
			fieldname: "cheque",
			label: __("Cheque"),
			fieldtype: "Link",
			options: "Receivable Cheque",
			// get_query: () => ({
			// 	filters: {
			// 		company: frappe.query_report.get_filter_value("company"),
			// 		party: frappe.query_report.get_filter_value("party"),
			// 		workflow_state : "Cheque Rejected"
			// 	},
			// }),
			get_query: () => {
				let conditions = { company: frappe.query_report.get_filter_value("company"), workflow_state : "Cheque Rejected"} ;
				let party_filter = frappe.query_report.get_filter_value("party") ;
				if (party_filter) {
					conditions["party"] = party_filter
				}
				return { filters : conditions}
			}
		},
		{
			fieldname: "status",
			label: __("Status"),
			fieldtype: "Select",
			options: ["", "Not Collected", "Partially Collected", "Fully Collected"].join("\n"),
		},
		{
			fieldname: "from_date",
			label: __("Collections From"),
			fieldtype: "Date",
		},
		{
			fieldname: "to_date",
			label: __("Collections To"),
			fieldtype: "Date",
		},
	],

	tree: true,
	name_field: "cheque",
	parent_field: "parent_cheque",
	initial_depth: 0,

	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (!data) return value;

		// cheque rows: bold; ledger rows: lighter
		if (data.indent === 0 && ["cheque", "paid_amount"].includes(column.fieldname)) {
			value = `<b>${value}</b>`;
		}
		if (data.indent === 1) {
			value = `<span style="color: var(--text-muted)">${value}</span>`;
		}

		if (column.fieldname === "outstanding_amount" && data.indent === 0 && flt(data.outstanding_amount) > 0) {
			value = `<span style="color: var(--red-600); font-weight: 600">${value}</span>`;
		}

		if (column.fieldname === "status" && data.status) {
			const color = {
				"Fully Collected": "green",
				"Partially Collected": "orange",
				"Not Collected": "red",
			}[data.status];
			value = `<span class="indicator-pill ${color}">${__(data.status)}</span>`;
		}

		return value;
	},
};