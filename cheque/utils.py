import frappe
import click


def before_app_uninstall(app_name):
    """ Remove Custom Field After Uninstall App """
    delete_custom_field(app_name)


def delete_custom_field(app_name):
    click.secho(
		"Removing Custom Field And Property Setter From App => {} ".format(app_name) ,
		fg="green"
	)
    fixtures = frappe.get_hooks("fixtures")

    for row in fixtures :
        doctype , filters = row.get("dt") , row.get("filters", {})
        frappe.db.delete(doctype , filters)
    
    frappe.db.commit()
