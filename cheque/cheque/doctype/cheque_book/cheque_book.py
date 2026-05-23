# Copyright (c) 2024, Eg Basel Waheed and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _
from frappe.utils import cint

class ChequeBook(Document):


	def validate(self) :
		self.validate_swift_number()
		self.validate_duplicate_serials_of_account()
		self.validate_start_or_end_serials()


	def validate_swift_number(self):

		custom_swift_number =  frappe.db.get_value("Account" , self.bank_account , "custom_swift_number")

		if not custom_swift_number :

			frappe.throw(_("Account {} Must Have Swift Number".format(self.bank_account)))

		if not self.bank_number :
			
			self.bank_number = custom_swift_number


	def validate_duplicate_serials_of_account(self) :

		if frappe.db.exists(self.doctype , { 
				"serial_start" : [ ">=" ,self.serial_start ] ,
				"serial_end" : ["<=",self.serial_end ] ,
				"bank_account" : self.bank_account  ,
				"name" : ["!=" , self.name ] ,
				"docstatus" : ["!=" , 2]
			} ) :

			frappe.throw(_("This Serial Is Exists"))


	def validate_start_or_end_serials(self) :
		
		for bank_account in frappe.db.get_all(self.doctype , {"bank_account" : self.bank_account , "name" : ["!=" , self.name ] ,"docstatus" : ["!=" , 2] } , ["serial_start" , "serial_end" , "name"]) :

			if (self.serial_end in range( bank_account.get("serial_start") , bank_account.get("serial_end")  + 1)

				or self.serial_start in range( bank_account.get("serial_start") , bank_account.get("serial_end") + 1 )
			):
				frappe.throw(_("Serial Between {} , {} Taken in Document => {}".format(bank_account.get("serial_start") , bank_account.get("serial_end") , bank_account.get("name"))))


	def before_save(self) :
		# self.set_difference_between_serials()
		self.set_current_value()


	def set_current_value(self) :
		self.current = self.get("serial_start" , 0) - 1

	# def set_difference_between_serials(self) :
	# 	self.number_of_paper  = (self.serial_end - self.serial_start) + 1

	def check_if_current_number_true(self, current_number):
	    try:
	        current_number = int(current_number)
	    except (TypeError, ValueError):
	        return False
	    return self.serial_start <= current_number <= self.serial_end and self.current == (current_number - 1)
	

	def update_is_finished(self , current_number) :
		return True if current_number == self.serial_end else False
	
		

def get_active_cheque_book(bank_account:str) :
	
	# return frappe.db.sql("""
	# 						SELECT 
	# 								name serial_start , current  
	# 						FROM `tabCheque Book` 
	# 						WHERE docstatus = 1 
	# 							AND is_finished = 0
	# 							AND bank_account = %(bank_account)s
	# 						ORDER BY serial_start ASC;
	# """, {
	# 	"bank_account" : bank_account
	# 	} , as_dict=1)

	# all_cheque_book = frappe.db.get_all("Cheque Book" , { "docstatus" : 1 , "is_finished" : 0 , "bank_account" : bank_account } ,["current" , "name" , "MIN(serial_start) as serial_start"])

	# if all_cheque_book :
		


	return frappe.db.get_all("Cheque Book" , { "docstatus" : 1 , "is_finished" : 0 , "bank_account" : bank_account } ,["current" , "name" , "MIN(serial_start) as serial_start"])





