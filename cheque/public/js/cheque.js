class CustomWorkflow extends frappe.ui.form.States {
	show_actions() {
		var added = false;
		var me = this;

		// if the loaded doc is dirty, don't show workflow buttons
		if (this.frm.doc.__unsaved === 1) {
			return;
		}

		function has_approval_access(transition) {
			let approval_access = false;
			const user = frappe.session.user;
			if (
				user === "Administrator" ||
				transition.allow_self_approval ||
				user !== me.frm.doc.owner
			) {
				approval_access = true;
			}
			return approval_access;
		}

		frappe.workflow.get_transitions(this.frm.doc).then((transitions) => {
			this.frm.page.clear_actions_menu();
			transitions.forEach((d) => {
				if (frappe.user_roles.includes(d.allowed) && has_approval_access(d)) {
					added = true;
					me.frm.page.add_action_item(__(d.action),async function () {
						// set the workflow_action for use in form scripts
						me.frm.selected_workflow_action = d.action;
						if (me.frm.doc.doctype  == "Receivable Cheque" && d.action != "Cancel") {
							console.log(d.action)
							frappe.prompt([
								{
									label: 'Cheque Date',
									fieldname: 'cheque_date',
									fieldtype: 'Date',
									reqd : 1
								},

								{
									fieldtype : 'Section Break',
									hidden : d.action == "Collect" ? 0 : 1
								},
								{
									label : 'Bank expenses Account' ,
									fieldname : 'bank_expense_account' ,
									fieldtype : 'Link',
									options : 'Account',
									get_query : function () {
										return {
											filters: {
												"is_group": 0,
												"company": me.frm.doc.company ,
												"account_type": "Expense Account"
											}
										}
									},
									hidden : d.action == "Collect" ? 0 : 1
								},
								{
									label : __("Cost Center") ,
									fieldname : 'cost_center' ,
									fieldtype : 'Link',
									options : 'Cost Center',
									get_query : function () {
										return {
											filters: {
												"is_group": 0,
												"company": me.frm.doc.company ,
											}
										}
									},
									hidden : d.action == "Collect" ? 0 : 1,
                                    reqd : d.action == "Collect" ? 0 : 1,
								},

	
								{
									fieldtype : 'Column Break',
									hidden : d.action == "Collect" ? 0 : 1
								},
								{
									label : 'Amount' ,
									fieldname : 'amount' ,
									fieldtype : 'Float',
									hidden : d.action == "Collect" ? 0 : 1
								}
							], async (values) => {
								await me.frm.call({
									method : "set_cheque_date" ,
									doc: me.frm.doc ,
									args : {
										cheque_date : values.cheque_date,
										bank_expense_account : values.bank_expense_account || null,
										amount : values.amount || null,
										cost_center : values.cost_center || null,
									},
								})
								// me.frm.save('Update');
								frappe.dom.freeze();
								me.frm.script_manager.trigger("before_workflow_action").then(() => {
									frappe
										.xcall("frappe.model.workflow.apply_workflow", {
											doc: me.frm.doc,
											action: d.action,
										})
										.then((doc) => {
											frappe.model.sync(doc);
											me.frm.refresh();
											me.frm.selected_workflow_action = null;
											me.frm.script_manager.trigger("after_workflow_action");
										})
										.finally(() => {
											frappe.dom.unfreeze();
										});
								});
					
								
							})
						} else {
							frappe.dom.freeze();
							me.frm.script_manager.trigger("before_workflow_action").then(() => {
								frappe
									.xcall("frappe.model.workflow.apply_workflow", {
										doc: me.frm.doc,
										action: d.action,
									})
									.then((doc) => {
										frappe.model.sync(doc);
										me.frm.refresh();
										me.frm.selected_workflow_action = null;
										me.frm.script_manager.trigger("after_workflow_action");
									})
									.finally(() => {
										frappe.dom.unfreeze();
									});
							});
						}

					});
				}
			});

			this.setup_btn(added);
		});
	}
}


frappe.ui.form.States = CustomWorkflow;
