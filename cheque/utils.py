import frappe
import click
import os
from frappe.core.doctype.data_import.data_import import  import_doc

def before_app_uninstall(app_name):
    """ Remove Custom Field After Uninstall App """
    delete_custom_field(app_name)


def delete_custom_field(app_name):

    workflow = { "dt" : "Workflow", "filters" : [ [ "name" , "in" , ( "Payable Cheque", "Receivable Cheque" )]] }

    click.secho(
		"Removing Custom Field From App => {} ".format(app_name) ,
		fg="red"
	)

    fixtures = frappe.get_hooks("fixtures")

    fixtures.append(workflow)

    for row in fixtures :
        doctype , filters = row.get("dt") , row.get("filters", {})
        frappe.db.delete(doctype , filters)
    
    frappe.db.commit()


def after_app_install(app_name):
    """ Install Workflow After App Install """ 
    install_work_flow(app_name)


def install_work_flow(app_name):
    click.secho(
        "Installing Workflow Cheque For App => {} ".format(app_name) ,
        fg="green"
    )

    files_path = frappe.get_app_path(app_name ,"files")

    for fname in os.listdir(files_path):

        file_path = frappe.get_app_path(app_name, "files", fname)

        import_doc(file_path)
