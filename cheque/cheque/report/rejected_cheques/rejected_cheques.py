# Rejected Cheques: every rejected cheque, how much was collected, and the
# Rejected Cheque Ledger entries under each cheque (tree view).

import frappe
from frappe import _
from frappe.query_builder.functions import Coalesce
from frappe.utils import flt

CHEQUE = "Receivable Cheque"
LEDGER = "Rejected Cheque Ledger"
REJECTED_STATE = "Cheque Rejected"

STATUS_NOT_COLLECTED = "Not Collected"
STATUS_PARTIAL = "Partially Collected"
STATUS_FULL = "Fully Collected"


def execute(filters=None):
	filters = frappe._dict(filters or {})

	cheques = get_cheques(filters)
	ledger_map = get_ledger_entries([c.name for c in cheques], filters)

	data = []
	for cheque in cheques:
		data.append(cheque_row(cheque))
		for entry in ledger_map.get(cheque.name, []):
			data.append(ledger_row(entry))

	return get_columns(), data, None, get_chart(cheques), get_summary(cheques)


def get_cheques(filters):
	cheque = frappe.qb.DocType(CHEQUE)
	query = (
		frappe.qb.from_(cheque)
		.select(
			cheque.name,
			cheque.reference_no,
			cheque.party,
			Coalesce(cheque.paid_amount, 0).as_("paid_amount"),
			Coalesce(cheque.collected_amount, 0).as_("collected_amount"),
		)
		.where(cheque.workflow_state == REJECTED_STATE)
		.orderby(cheque.name)
	)
	if filters.company:
		query = query.where(cheque.company == filters.company)
	if filters.party:
		query = query.where(cheque.party == filters.party)
	if filters.cheque:
		query = query.where(cheque.name == filters.cheque)

	cheques = query.run(as_dict=True)
	for c in cheques:
		c.outstanding_amount = flt(c.paid_amount) - flt(c.collected_amount)
		c.status = get_status(c)

	if filters.status:
		cheques = [c for c in cheques if c.status == filters.status]
	return cheques


def get_status(cheque):
	if flt(cheque.outstanding_amount) <= 0.005:
		return STATUS_FULL
	if flt(cheque.collected_amount) > 0:
		return STATUS_PARTIAL
	return STATUS_NOT_COLLECTED


def get_ledger_entries(cheque_names, filters):
	if not cheque_names:
		return {}

	ledger = frappe.qb.DocType(LEDGER)
	query = (
		frappe.qb.from_(ledger)
		.select(ledger.name, ledger.cheque, ledger.posting_date, ledger.payment_entry, ledger.collected_amount)
		.where(ledger.cheque.isin(cheque_names))
		.where(ledger.is_cancelled == 0)
		.orderby(ledger.posting_date)
		.orderby(ledger.creation)
	)
	if filters.from_date:
		query = query.where(ledger.posting_date >= filters.from_date)
	if filters.to_date:
		query = query.where(ledger.posting_date <= filters.to_date)

	ledger_map = {}
	for entry in query.run(as_dict=True):
		ledger_map.setdefault(entry.cheque, []).append(entry)
	return ledger_map


def cheque_row(c):
	paid = flt(c.paid_amount)
	return {
		"indent": 0,
		"cheque": c.name,
		"reference_no": c.reference_no,
		"party": c.party,
		"paid_amount": paid,
		"collected_amount": flt(c.collected_amount),
		"outstanding_amount": flt(c.outstanding_amount),
		"collected_percent": flt(c.collected_amount) / paid * 100 if paid else 0,
		"status": c.status,
	}


def ledger_row(e):
	return {
		"indent": 1,
		"parent_cheque": e.cheque,
		"posting_date": e.posting_date,
		"payment_entry": e.payment_entry,
		"collected_amount": flt(e.collected_amount),
	}


def get_columns():
	return [
		{"fieldname": "cheque", "label": _("Cheque"), "fieldtype": "Link", "options": CHEQUE, "width": 190},
		{"fieldname": "reference_no", "label": _("Cheque No"), "fieldtype": "Data", "width": 120},
		{"fieldname": "party", "label": _("Customer"), "fieldtype": "Link", "options": "Customer", "width": 180},
		{"fieldname": "posting_date", "label": _("Collection Date"), "fieldtype": "Date", "width": 110},
		{"fieldname": "payment_entry", "label": _("Payment Entry"), "fieldtype": "Link", "options": "Payment Entry", "width": 170},
		{"fieldname": "paid_amount", "label": _("Cheque Amount"), "fieldtype": "Currency", "width": 130},
		{"fieldname": "collected_amount", "label": _("Collected"), "fieldtype": "Currency", "width": 130},
		{"fieldname": "outstanding_amount", "label": _("Outstanding"), "fieldtype": "Currency", "width": 130},
		{"fieldname": "collected_percent", "label": _("Collected %"), "fieldtype": "Percent", "width": 100},
		{"fieldname": "status", "label": _("Status"), "fieldtype": "Data", "width": 140},
	]


def get_chart(cheques):
	collected = sum(flt(c.collected_amount) for c in cheques)
	outstanding = sum(max(flt(c.outstanding_amount), 0) for c in cheques)
	if not (collected or outstanding):
		return None
	return {
		"data": {
			"labels": [_("Collected"), _("Outstanding")],
			"datasets": [{"values": [collected, outstanding]}],
		},
		"type": "donut",
		"colors": ["#29CD42", "#FF5858"],
		"height": 260,
	}


def get_summary(cheques):
	total = sum(flt(c.paid_amount) for c in cheques)
	collected = sum(flt(c.collected_amount) for c in cheques)
	outstanding = sum(max(flt(c.outstanding_amount), 0) for c in cheques)
	open_count = sum(1 for c in cheques if c.status != STATUS_FULL)

	return [
		{"value": len(cheques), "label": _("Rejected Cheques"), "datatype": "Int", "indicator": "Blue"},
		{"value": total, "label": _("Total Amount"), "datatype": "Currency", "indicator": "Blue"},
		{"value": collected, "label": _("Collected"), "datatype": "Currency", "indicator": "Green"},
		{"value": outstanding, "label": _("Outstanding"), "datatype": "Currency", "indicator": "Red"},
		{"value": open_count, "label": _("Still Open"), "datatype": "Int", "indicator": "Orange"},
	]