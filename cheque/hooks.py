from . import __version__ as app_version

app_name = "cheque"
app_title = "Cheque"
app_publisher = "Eg Basel Waheed"
app_description = "Cheque"
app_email = "baselwaheed66@gmail.com"
app_license = "MIT"

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/cheque/css/cheque.css"
app_include_js = "/assets/cheque/js/cheque.js"

# include js, css files in header of web template
# web_include_css = "/assets/cheque/css/cheque.css"
# web_include_js = "/assets/cheque/js/cheque.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "cheque/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {"Payment Entry" : "public/js/payment_entry.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
#	"methods": "cheque.utils.jinja_methods",
#	"filters": "cheque.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "cheque.install.before_install"
# after_install = "cheque.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "cheque.uninstall.before_uninstall"
# after_uninstall = "cheque.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

before_app_install = "cheque.utils.before_app_install"
# after_app_install = "cheque.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "cheque.utils.before_app_uninstall"
before_app_uninstall = "cheque.utils.before_app_uninstall"
# app_include_icons ="public/icons/icons.svg"
# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "cheque.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
#	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
#	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
#	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Payment Entry": {
		"on_submit": "cheque.doctype_event.payment_entry.payment_entry_on_submit",
		"on_cancel": "cheque.doctype_event.payment_entry.payment_entry_on_cancel",
		# "on_trash": "method"
	}
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
#	"all": [
#		"cheque.tasks.all"
#	],
#	"daily": [
#		"cheque.tasks.daily"
#	],
#	"hourly": [
#		"cheque.tasks.hourly"
#	],
#	"weekly": [
#		"cheque.tasks.weekly"
#	],
#	"monthly": [
#		"cheque.tasks.monthly"
#	],
# }

# Testing
# -------

# before_tests = "cheque.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
#	"frappe.desk.doctype.event.event.get_events": "cheque.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
#	"Task": "cheque.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["cheque.utils.before_request"]
# after_request = ["cheque.utils.after_request"]

# Job Events
# ----------
# before_job = ["cheque.utils.before_job"]
# after_job = ["cheque.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
#	{
#		"doctype": "{doctype_1}",
#		"filter_by": "{filter_by}",
#		"redact_fields": ["{field_1}", "{field_2}"],
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_2}",
#		"filter_by": "{filter_by}",
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_3}",
#		"strict": False,
#	},
#	{
#		"doctype": "{doctype_4}"
#	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
#	"cheque.auth.validate"
# ]

fixtures = [
    {
        "dt" : ("Custom Field"),
        "filters" : [
            [ "name" , "in" , (
                # In Mode OF Payment Doctype
                "Mode of Payment-custom_column_break_nxro1",
                "Mode of Payment-custom_is_payable_cheque" ,
                "Mode of Payment-custom_is_receivable_cheque",
                "Mode of Payment-custom_section_break_vrd6k",
                # Account
                "Account-custom_swift_number" ,

                # Payment Entry

                "Payment Entry-custom_cheque_book" ,
                "Payment Entry-custom_cheque_bank_account" ,

                # Company 
                "Company-custom_cheque_settings",
                "Company-custom_payable_notes_account",
                "Company-custom_column_break_waz2i",
                "Company-custom_cheque_under_collection_account",
                "Company-custom_column_break_8lxj0",
                "Company-custom_receivable_notes_account",

                # Custom Field Workflow State
                "Receivable Cheque-workflow_state" ,
                "Payable Cheque-workflow_state",
            )]
        ]
    },
    # {
    #     "dt" : "Workflow State",
    #     "filters" : [
    #         [ "name" , "in" , (
    #             "Cheque Returned",
    #             "Cheque Deposited" ,
    #             "Cheque Received"
    #             "Cheque Collected",
    #             "Cheque Rejected",
    #             "Cheque Issued",
    #             "Cheque Cancelled"
    #             "Cheque Deducted"

    #         )]
    #     ]
    # },
    # {
    #     "dt" : "Workflow Action Master",
    #     "filters" : [
    #         [ "name" , "in" , (
    #             "Return" ,
    #             "Collect",
    #             "Cancel",
    #             "Deposit",
    #             "Deducted",
    #             "Reject",

    #         )]
    #     ]
    # },
    # {
    #     "dt" : "Workflow",
    #     "filters" : [
    #         [ "name" , "in" , (
    #             "Payable Cheque",
    #             "Receivable Cheque",
    #         )]
    #     ]
    # }
]