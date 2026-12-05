import frappe
from frappe import _
from collections import ChainMap
from frappe.query_builder.functions import Coalesce
from cheque import check_mode_payment_payable
from erpnext.accounts.doctype.sales_invoice.sales_invoice import get_bank_cash_account
from cheque.cheque.doctype.cheque_book.cheque_book import get_active_cheque_book

@frappe.whitelist()
def get_reference_number_of_cheque(mode_of_payment :str  , bank_account :str , company :str):

    cheque_reference = 0

    if check_mode_payment_payable(mode_of_payment) :
        
        # default_account = get_bank_cash_account(mode_of_payment , company).get("account")

        active_book = get_active_cheque_book(bank_account)

        cheque_reference , active_book = get_next_value_or_start_value(active_book)
            
    return { "cheque_reference" :  cheque_reference , "active_book" : active_book }



def get_next_value_or_start_value(active_book:list = []) -> int :
    cheque_reference  = 0 

    if active_book :

        # if len(active_book) > 1 :
        #     active_book = active_book[0]
        # else :
        active_book = dict(ChainMap(*active_book))

        if active_book.get("current") != None or active_book.get("name") != None :
            
            if active_book.get("current" , 0) > 0 :

                cheque_reference = active_book.get("current") + 1
            else :
                cheque_reference = active_book.get("serial_start")

            
            return cheque_reference , active_book.get("name")

        else :
            frappe.throw(_("This Account Don't have Cheque Book"))

    else :
        frappe.throw(_("This Account Don't have Cheque Book"))

        



@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_uncollected_cheques(doctype, txt, searchfield, start, page_len, filters):
    cheque = frappe.qb.DocType(doctype)
    filters = filters or {}

    query = (
        frappe.qb.from_(cheque)
        .select(cheque.name, cheque.party, cheque.paid_amount, cheque.collected_amount)
        .where(Coalesce(cheque.paid_amount, 0) != Coalesce(cheque.collected_amount, 0))
        .where(cheque.workflow_state == 'Cheque Rejected')
        .orderby(cheque.name)
        .limit(page_len)
        .offset(start)
    )

    if txt:
        query = query.where(
            (cheque.name.like(f"%{txt}%")) | (cheque[searchfield or "name"].like(f"%{txt}%"))
        )
    if filters.get("company"):
        query = query.where(cheque.company == filters["company"])
    if filters.get("party"):
        query = query.where(cheque.party == filters["party"])

    return query.run()