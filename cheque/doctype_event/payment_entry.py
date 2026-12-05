import frappe
from frappe import _
from frappe.utils import flt
from frappe.query_builder.functions import Sum
from cheque import check_mode_payment_payable, check_mode_payment_receivable
from cheque.cheque.doctype.cheque_book.cheque_book import get_active_cheque_book

RECEIVABLE_CHEQUE = "Receivable Cheque"
LEDGER = "Rejected Cheque Ledger"


def payment_entry_on_submit(doc: dict = {}, event: str = "") -> None:
    create_payable_cheque(doc)
    create_receivable_cheque(doc)
    handle_receive_rejected(doc)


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
    cancel_ledger_of_rejected_cheque(doc)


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



def handle_receive_rejected(doc, method=None):
	if not (doc.custom_is_advance and doc.custom_rejected_cheques):
		return

	original_cheques = get_cheques(doc.custom_rejected_cheques)
	validate_rejected_cheques(doc.party, doc.custom_rejected_cheques, original_cheques)
	update_and_make_ledger_for_rejected_cheque(doc, original_cheques)
    
        
        
def validate_rejected_cheques(party, cheques, original_cheques):
	added = {}  # same cheque in more than one row
	for row in cheques:
		original = original_cheques.get(row.cheque)
		if not original:
			frappe.throw(_("Row {0}: Cheque {1} does not exist").format(row.idx, row.cheque))

		if party != original.party:
			frappe.throw(
				_("Row {0}: Cheque {1} does not belong to party {2}").format(
					row.idx, original.reference_no, party
				)
			)

		added[row.cheque] = added.get(row.cheque, 0) + flt(row.amount)
		if flt(original.collected_amount) + added[row.cheque] > flt(original.paid_amount):
			frappe.throw(
				_("Row {0}: Amount is more than the remaining amount of cheque {1}").format(
					row.idx, original.reference_no
				)
			)
    
    
def get_cheques(cheques):
	names = list({row.cheque for row in cheques})
	rows = frappe.get_all(
		RECEIVABLE_CHEQUE,
		filters={"name": ["in", names]},
		fields=["name", "paid_amount", "collected_amount", "party", "reference_no"],
	)
	return {row.name: row for row in rows}
    

def update_and_make_ledger_for_rejected_cheque(doc, original_cheques):
	for row in doc.custom_rejected_cheques:
		add_rejected_cheque_ledger(doc, row)
		change_collected_amount(row.cheque, flt(row.amount))
        
    
def add_rejected_cheque_ledger(doc, row):
	ledger = frappe.new_doc(LEDGER)
	ledger.posting_date = doc.posting_date
	ledger.cheque = row.cheque
	ledger.payment_entry = doc.name
	ledger.collected_amount = flt(row.amount)
	ledger.insert(ignore_permissions=True)
    
    
    
def cancel_ledger_of_rejected_cheque(doc, method=None):
	if not (doc.custom_is_advance and doc.custom_rejected_cheques):
		return

	ledger = frappe.qb.DocType(LEDGER)

	# amounts actually recorded for this payment, per cheque
	totals = (
		frappe.qb.from_(ledger)
		.select(ledger.cheque, Sum(ledger.collected_amount).as_("amount"))
		.where(ledger.payment_entry == doc.name)
		.where(ledger.is_cancelled == 0)
		.groupby(ledger.cheque)
		.run(as_dict=True)
	)

	(
		frappe.qb.update(ledger)
		.set(ledger.is_cancelled, 1)
		.where(ledger.payment_entry == doc.name)
		.where(ledger.is_cancelled == 0)
		.run()
	)

	for row in totals:
		change_collected_amount(row.cheque, -flt(row.amount))



def change_collected_amount(cheque_name, delta):
	"""Add (or subtract) in one SQL statement, so two payments at the same time can't overwrite each other."""
	cheque = frappe.qb.DocType(RECEIVABLE_CHEQUE)
	(
		frappe.qb.update(cheque)
		.set(cheque.collected_amount, cheque.collected_amount + delta)
		.where(cheque.name == cheque_name)
		.run()
	)
 
 
def delete_rejected_cheque_ledger(doc, method=None):
	frappe.db.delete(LEDGER, {"payment_entry": doc.name, "is_cancelled": 1})