
__version__ = '14.0.1'


import frappe
from erpnext import get_default_company


def check_mode_payment_payable(mode_of_payment:str) :

    return frappe.db.get_value("Mode of Payment" , mode_of_payment , "custom_is_payable_cheque")


def check_mode_payment_receivable(mode_of_payment:str) :

    return frappe.db.get_value("Mode of Payment" , mode_of_payment , "custom_is_receivable_cheque")


def get_default_accounts_of_company(company:str) -> dict :

    if not company :
        company = get_default_company()

    return frappe.db.get_value("Company" , {"name":company} , [
        "custom_payable_notes_account" ,
        "custom_cheque_under_collection_account" ,
        "custom_receivable_notes_account" ,
        
        ], as_dict=True)


def create_journal_entry_for_cheque(**kwargs) :

    new_journal_entry = frappe.new_doc("Journal Entry")
    new_journal_entry.voucher_type = "Journal Entry"
    new_journal_entry.cheque_no = kwargs.get("cheque_no")
    new_journal_entry.cheque_date = kwargs.get("cheque_date")
    new_journal_entry.company = kwargs.get("company")
    new_journal_entry.posting_date = kwargs.get("posting_date")

    for account in kwargs.get("accounts") :
        new_journal_entry.append("accounts" , {
            "account" : account.get("account") ,
            "debit" :account.get("debit" , 0) ,
            "debit_in_account_currency" : account.get("debit_in_account_currency" , 0),
            "credit" : account.get("credit" , 0),
            "credit_in_account_currency" :  account.get("credit_in_account_currency" , 0) ,
            "party" : account.get("party") ,
            "party_type" : account.get("party_type") ,
            "cost_center" : account.get("cost_center"),
        })

    new_journal_entry.flags.ignore_permissions = 1
    new_journal_entry.save(ignore_permissions=1)
    new_journal_entry.submit()

    return new_journal_entry
