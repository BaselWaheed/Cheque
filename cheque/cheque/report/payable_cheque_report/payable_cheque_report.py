# Copyright (c) 2024, Eg Basel Waheed and contributors
# For license information, please see license.txt

import frappe
from erpnext import get_company_currency , get_default_currency

def execute(filters=None):

    columns = get_columns(filters)
    data = get_data(filters)

    return columns, data


def get_columns(filters=None):
    columns = [
        {
            "fieldname": "posting_date",
            "fieldtype": "Date",
            "label": "Posting Date",
            "width": 110
        },
        {
            "fieldname": "reference_date",
            "fieldtype": "Date",
            "label": "Reference Date",
            "width": 130
        },
        {
            "fieldname": "company",
            "fieldtype": "Link",
            "label": "Company",
            "options": "Company",
            "width": 250
        },
        {
            "fieldname": "reference_no", 
            "fieldtype": "Data",
            "label": "Reference No", 
            "width": 150
        },
        {
            "fieldname": "workflow_state", 
            "fieldtype": "Data",
            "label": "Status", 
            "width": 150
        },
        {
            "fieldname": "party", 
            "fieldtype": "Dynamic Link",
            "label": "Party", 
            "options": "party_type", 
            "width": 300
        },
        {
            "fieldname": "party_type", 
            "fieldtype": "Link",
            "label": "Party Type", 
            "options": "DocType", 
            "width": 110
        },
        {
            "fieldname": "paid_amount", 
            "fieldtype": "Data",
            "label": "Paid Amount", 
            "width": 160
        },
        {
            "fieldname": "payment_entry", 
            "fieldtype": "Link",
            "label": "Payment Entry", 
            "options": "Payment Entry", 
            "width": 200
        },
    ]

    return columns


def get_data(filters=None):
    conditions = ""

    if filters.get("from_date") and filters.get("to_date"):

        conditions += " AND reference_date BETWEEN %(from_date)s  AND %(to_date)s "
    
    if filters.get("workflow_state") :
        conditions += " AND workflow_state = %(workflow_state)s"

    if filters.get("company") :
        conditions += " AND company = %(company)s"

    if filters.get("party") :
        conditions += " AND party = %(party)s"

    if filters.get("paid_amount") :
        conditions += " AND paid_amount = %(paid_amount)s"

    data = frappe.db.sql("""
                            SELECT 
                                posting_date , company ,reference_date ,
                                reference_no , workflow_state, party_type ,
                                party , CONCAT(%(default_currency)s, " ", FORMAT(paid_amount , 2) )as paid_amount , payment_entry 
                            FROM `tabPayable Cheque`
                            WHERE 1=1
                            {conditions}
							ORDER BY reference_no ASC;
    """.format(conditions=conditions) ,
    {
        "from_date": filters.get("from_date"),
        "to_date": filters.get("to_date"),
        "workflow_state" : filters.get("workflow_state"),
        "company" : filters.get("company"),
        "party" : filters.get("party"),
        "paid_amount" : filters.get("paid_amount"),
        "default_currency" : f"{get_default_currency()}  " if get_default_currency() else " ",

    }, as_dict=1)

    return data
