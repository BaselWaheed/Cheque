# Copyright (c) 2024, Eg Basel Waheed and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _
from frappe.utils import today
from cheque import create_journal_entry_for_cheque , get_default_accounts_of_company

class ReceivableCheque(Document):

	@frappe.whitelist()
	def set_cheque_date(self , cheque_date ,amount  , bank_expense_account , cost_center) :

		fields_dict = {"cheque_date" : cheque_date }
		if  amount  and bank_expense_account and cost_center:
			fields_dict.update({
				"bank_expense_amount" : amount ,
				"bank_expense_account" : bank_expense_account ,
				"cost_center" : cost_center ,
			})

		frappe.db.set_value(self.doctype, self.name ,fields_dict ,update_modified=False)
		frappe.db.commit()
	
	def validate_account(self):

		if self.mode_of_payment == "Bank" and not self.bank_account :
			frappe.throw(_("Bank Account is Missing"))
		elif self.mode_of_payment == "Cash" and not self.cash_account :
			frappe.throw(_("Cash Account is Missing"))
	
	def on_update_after_submit(self) :
		accounts  = [] 
		self.validate_account()
		if self.workflow_state == "Cheque Deposited" :
			self.make_deposit_action(accounts)
		
		if self.workflow_state == "Cheque Collected" :
			self.make_collect_action(accounts)
			self.db_set("collected_amount" , self.paid_amount)

		if self.workflow_state == "Cheque Returned" :
			self.make_return_action(accounts)

		if self.workflow_state == "Cheque Rejected" :
			self.make_reject_action(accounts)

		if not  self.workflow_state == "Cheque Received"  :
			self.create_journal_entry(accounts)

		self.reload()


	def make_deposit_action(self , accounts ) :
		accounts.append({
			"account" : get_default_accounts_of_company(self.company).get("custom_cheque_under_collection_account") ,
			"debit" : self.paid_amount ,
			"debit_in_account_currency" : self.paid_amount ,
		})
		accounts.append({
			"account" : get_default_accounts_of_company(self.company).get("custom_receivable_notes_account") ,
			"credit" : self.paid_amount ,
			"credit_in_account_currency" : self.paid_amount
		})


	def make_collect_action(self , accounts) :
		if self.mode_of_payment == "Bank" :
			accounts.append({
				"account" : self.bank_account ,
				"debit" : self.paid_amount ,
				"debit_in_account_currency" : self.paid_amount ,
			})
			accounts.append({
				"account" : get_default_accounts_of_company(self.company).get("custom_cheque_under_collection_account") ,
				"credit" : self.paid_amount ,
				"credit_in_account_currency" : self.paid_amount
			})

			if self.bank_expense_amount > 0  and self.bank_expense_account and self.cost_center :

				accounts.append({
					"account" : self.bank_account ,
					"credit" : self.bank_expense_amount ,
					"credit_in_account_currency" : self.bank_expense_amount
				})

				accounts.append(({
					"account" : self.bank_expense_account ,
					"debit" : self.bank_expense_amount ,
					"debit_in_account_currency" : self.bank_expense_amount ,
					"cost_center" : self.cost_center ,
				}))
		elif self.mode_of_payment == "Cash" :
			accounts.append({
				"account" : self.cash_account ,
				"debit" : self.paid_amount ,
				"debit_in_account_currency" : self.paid_amount ,
			})
			accounts.append({
				"account" : get_default_accounts_of_company(self.company).get("custom_receivable_notes_account") ,
				"credit" : self.paid_amount ,
				"credit_in_account_currency" : self.paid_amount
			})

	
	def make_return_action(self , accounts):
		
		last_journal_entry = self.get_last_journal_entry()

		for journal_entry_account in last_journal_entry :

			# if journal_entry_account.get('debit') :
			accounts.append({
				"account" : journal_entry_account.get("account") ,
				"debit" : journal_entry_account.get("credit") ,
				"debit_in_account_currency" : journal_entry_account.get("credit_in_account_currency") ,
				"credit" : journal_entry_account.get("debit") ,
				"credit_in_account_currency" : journal_entry_account.get("debit_in_account_currency") 
			})


	def make_reject_action(self , accounts) :

		paid_from , paid_to = self.get_payment_entry_accounts()
		
		accounts.append({
			"account" :  paid_from ,
			"party" : self.party ,
			"party_type" : self.party_type ,
			"debit" : self.paid_amount ,
			"debit_in_account_currency" : self.paid_amount ,
		})
		accounts.append({
			"account" : paid_to ,
			"credit" : self.paid_amount ,
			"credit_in_account_currency" : self.paid_amount
		})

	def get_payment_entry_accounts(self) :

		return frappe.db.get_value("Payment Entry" , {"name" :self.payment_entry } , ["paid_from" , "paid_to"])
	


	def get_last_journal_entry(self) :
		
		if len(self.cheque_reference) > 1 :

			last_journal_entry = self.cheque_reference[-1]

			return frappe.get_all("Journal Entry Account" , {"parent" :last_journal_entry.get("journal_entry") } , [
					"account" ,
					"credit" , 
					"credit_in_account_currency" ,
					"debit" ,
					"debit_in_account_currency"
				])
		
	


	def create_journal_entry(self , accounts) :
		
		journal_entry = create_journal_entry_for_cheque(
			cheque_no = self.reference_no ,
			cheque_date = self.reference_date ,
			company = self.company ,
			posting_date = self.cheque_date or today() ,
			accounts = accounts 
		)
		self.create_cheque_reference(journal_entry)


	def create_cheque_reference(self , journal_entry ) :
		frappe.get_doc({
			"doctype" : "Cheque Reference" ,
			"parent" : self.name , 
			"date" : journal_entry.posting_date ,
			"journal_entry" : journal_entry.name ,
			"cheque_status" : self.workflow_state ,
			"parenttype" : self.doctype ,
			'parentfield': 'cheque_reference' ,
			"idx" : len(self.cheque_reference) + 1 
		}).submit()


	def on_cancel(self) :

		self.cancel_payment_entry()
		self.cancel_journal_entry()

	def cancel_payment_entry(self) :
		if frappe.db.exists("Payment Entry" , {"name" : self.payment_entry , "docstatus" : 1 }) :
			frappe.get_doc("Payment Entry" , self.payment_entry).cancel()

	def cancel_journal_entry(self) :

		for entry in self.cheque_reference :
			if entry.get("journal_entry")  and entry.get("journal_entry") != None:
				if frappe.db.exists("Journal Entry" , {"name" : entry.journal_entry , "docstatus" : 1 }) :
					frappe.get_doc("Journal Entry" , entry.journal_entry).cancel()
