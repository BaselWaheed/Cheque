import frappe
from cheque import check_mode_payment_payable, check_mode_payment_receivable
from cheque.cheque.doctype.cheque_book.cheque_book import get_active_cheque_book
from frappe import _

def payment_entry_on_submit(doc: dict = {}, event: str = "") -> None:
    create_payable_cheque(doc)
    create_receivable_cheque(doc)
    # if check_mode_payment_payable(doc.mode_of_payment) and doc.payment_type == "Pay" and doc.custom_cheque_bank_account:
    #     create_payable_cheque_or_receivable_cheque(
    #         doctype="Payable Cheque",
    #         posting_date=doc.posting_date,
    #         reference_no=doc.reference_no,
    #         reference_date=doc.reference_date,
    #         company=doc.company,
    #         party_type=doc.party_type,
    #         party=doc.party,
    #         remarks=doc.remarks,
    #         payment_entry=doc.name,
    #         bank_account=doc.custom_cheque_bank_account,
    #         paid_amount=doc.paid_amount

    #     )
    #     update_current_value_in_cheque_book(
    #         active_book=doc.custom_cheque_book,
    #         reference_no=doc.reference_no,
    #         bank_account=doc.custom_cheque_bank_account,
    #         default_account=doc.paid_from,
    #         payment_entry=doc.name
    #     )

    # elif check_mode_payment_receivable(doc.mode_of_payment) and doc.payment_type == "Receive":
    #     pass


def create_payable_cheque(doc :dict = {}) :
    if check_mode_payment_payable(doc.mode_of_payment) and doc.payment_type == "Pay" and doc.custom_cheque_bank_account:
        reference_doctype , reference_docname =  create_payable_cheque_or_receivable_cheque(
            doctype="Payable Cheque",
            posting_date=doc.posting_date,
            reference_no=doc.reference_no,
            reference_date=doc.reference_date,
            company=doc.company,
            party_type=doc.party_type,
            party=doc.party,
            remarks=doc.remarks,
            payment_entry=doc.name,
            bank_account=doc.custom_cheque_bank_account,
            paid_amount=doc.paid_amount,
            cheque_book = doc.get("custom_cheque_book")

        )
        update_current_value_in_cheque_book(
            active_book=doc.custom_cheque_book,
            reference_no=doc.reference_no,
            bank_account=doc.custom_cheque_bank_account,
            default_account=doc.paid_from,
            payment_entry=doc.name
        )
        reference_link = '<a href="/app/Form/{0}/{1}">{1}</a>'.format(
		    reference_doctype, reference_docname
	    )
        frappe.msgprint(title= _("Success") , msg= _("{0} is Created Sucssfully =>  {1}").format( _(reference_doctype), reference_link ), indicator="green")


def create_receivable_cheque(doc:dict = {}) :

    if check_mode_payment_receivable(doc.mode_of_payment) and doc.payment_type == "Receive":
        reference_doctype , reference_docname = create_payable_cheque_or_receivable_cheque(
            doctype="Receivable Cheque",
            posting_date=doc.posting_date,
            reference_no=doc.reference_no,
            reference_date=doc.reference_date,
            company=doc.company,
            party_type=doc.party_type,
            party=doc.party,
            remarks=doc.remarks,
            payment_entry=doc.name,
            paid_amount=doc.paid_amount
        )
        reference_link = '<a href="/app/Form/{0}/{1}" style="font-weight: bold;font-size:16px;color :green;">{1}</a>'.format(
		    reference_doctype, reference_docname
	    )
        frappe.msgprint(title= _("Success") , msg= _("{0} is Created Sucssfully =>  {1}").format( _(reference_doctype), reference_link ), indicator="green")








def create_payable_cheque_or_receivable_cheque(**kwargs):

    new_cheque = frappe.get_doc({
        "doctype": kwargs.get("doctype"),
        "posting_date": kwargs.get("posting_date"),
        "reference_no": kwargs.get("reference_no"),
        "reference_date": kwargs.get("reference_date"),
        "company": kwargs.get("company"),
        "party_type": kwargs.get("party_type"),
        "party": kwargs.get("party"),
        "payment_entry": kwargs.get("payment_entry"),
        "remarks": kwargs.get("remarks"),
        "paid_amount": kwargs.get("paid_amount"),
        "bank_account": kwargs.get("bank_account"),
    })
    new_cheque.append("cheque_reference", {
        "date": kwargs.get("posting_date")
    })
    if kwargs.get("doctype") == "Payable Cheque":
                new_cheque.cheque_book =  kwargs.get("cheque_book")

    new_cheque.flags.ignore_permissions = 1
    new_cheque.save()
    new_cheque.submit()

    return new_cheque.doctype , new_cheque.name


def update_current_value_in_cheque_book(**kwargs):

    if kwargs.get("active_book") and kwargs.get("reference_no"):

        cheque_book = frappe.get_doc("Cheque Book", kwargs.get("active_book"))

        cheque_book_true_or_false  = cheque_book.check_if_current_number_true(kwargs.get("reference_no"))

        if not cheque_book_true_or_false :
            frappe.throw("Cheque Number is corrupted")

        is_finished = cheque_book.update_is_finished(kwargs.get("reference_no"))

        set_new_value(kwargs.get("active_book"), kwargs.get("reference_no") , is_finished)
        


def set_new_value(active_book, reference_no , is_finished):

    frappe.db.set_value("Cheque Book",  active_book, {
        "current": reference_no ,
        "is_finished": is_finished
    },   update_modified=False)
    frappe.db.commit()



def payment_entry_on_cancel(doc: dict = {}, event: str = "") -> None:
    cancel_payable_cheque(doc)


def cancel_payable_cheque(doc: dict = {}) -> None:

    if ( doc.payment_type == "Pay" 
        and doc.get("reference_no")
        and doc.get("reference_date")
        and doc.get("custom_cheque_bank_account") 
        and check_mode_payment_payable(doc.mode_of_payment)
    ):

        if frappe.db.exists("Payable Cheque", {
            "payment_entry":  doc.name,
            "reference_no": doc.reference_no,
            "reference_date": doc.reference_date,
            "docstatus": 1
        }):

            frappe.get_doc("Payable Cheque", {
                "payment_entry":  doc.name,
                "reference_no": doc.reference_no,
                "reference_date": doc.reference_date,
                "docstatus": 1

            }).cancel()
