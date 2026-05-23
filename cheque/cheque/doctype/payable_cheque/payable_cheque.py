# Copyright (c) 2024, Eg Basel Waheed and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from cheque import get_default_accounts_of_company , create_journal_entry_for_cheque
from frappe.utils import today, getdate
from frappe import _
from erpnext.accounts.party import get_party_account

class PayableCheque(Document):
    @frappe.whitelist()
    def set_cheque_date(self , cheque_date ,amount=0  , bank_expense_account=None , cost_center=None) :

        fields_dict = {"cheque_deducted_date" : cheque_date }
    #     if  amount  and bank_expense_account and cost_center:
    #         fields_dict.update({
    #             "bank_expense_amount" : amount ,
    #             "bank_expense_account" : bank_expense_account ,
    #             "cost_center" : cost_center ,
    #         })

        frappe.db.set_value(self.doctype, self.name ,fields_dict ,update_modified=False)
        frappe.db.commit()
    
    def on_update_after_submit(self) :
        accounts  = []
        if self.workflow_state == "Cheque Deducted" :
            self.create_journal_entry()
            self.reload()
        if self.workflow_state == "Cheque Returned" :
            self.make_return_action(accounts)


    def get_accounts_to_journal_entry(self) :
        accounts = []

        self.get_debit_account(accounts)
        self.get_credit_account(accounts)
        return accounts
    

    def get_debit_account(self , accounts) :
        debit_account = get_default_accounts_of_company(self.company)

        if not debit_account.get("custom_payable_notes_account") :
            frappe.throw(_("Default Account In Company Missing "))

        accounts.append({
            "account" : debit_account.get("custom_payable_notes_account") ,
            "debit" : self.paid_amount ,
            "debit_in_account_currency" : self.paid_amount ,
        })


    def get_credit_account(self , accounts) :
        accounts.append({
            "account" : self.bank_account ,
            "credit" : self.paid_amount ,
            "credit_in_account_currency" : self.paid_amount
        })


    def create_journal_entry(self) :
        accounts = self.get_accounts_to_journal_entry()

        journal_entry = create_journal_entry_for_cheque(
            cheque_no = self.reference_no ,
            cheque_date = self.reference_date ,
            company = self.company ,
            posting_date = getdate(self.cheque_deducted_date) ,
            accounts = accounts 
        )
        self.create_cheque_reference(journal_entry)


    def create_cheque_reference(self , journal_entry ) :
        frappe.get_doc({
            "doctype" : "Cheque Reference" ,
            "parent" : self.name , 
            "date" : getdate(self.cheque_deducted_date) ,
            "journal_entry" : journal_entry.name ,
            "cheque_status" : self.workflow_state ,
            "parenttype" : self.doctype ,
            'parentfield': 'cheque_reference' ,
            "idx" : len(self.cheque_reference) + 1
        }).submit()

    def make_return_action(self , accounts) :
        self.get_debit_account(accounts)
        self.get_party_account(accounts)
        journal_entry = create_journal_entry_for_cheque(
            cheque_no = self.reference_no ,
            cheque_date = self.reference_date ,
            company = self.company ,
            posting_date = today() ,
            accounts = accounts 
        )
        self.create_cheque_reference(journal_entry)
  
    def get_party_account(self , accounts) :
        party_account = get_party_account(self.party_type, self.party, self.company or frappe.defaults.get_defaults().get('company'))
        accounts.append({
            "account" : party_account ,
            "party_type" : self.party_type ,
            "party" : self.party ,
            "credit" : self.paid_amount ,
            "credit_in_account_currency" : self.paid_amount
        })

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

        

    


