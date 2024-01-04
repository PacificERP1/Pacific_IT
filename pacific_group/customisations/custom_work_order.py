import frappe
from frappe.model.naming import make_autoname


def autoname(doc,method):
		doc.custom_moulding_number = make_autoname("XX"+ "-" +".###") 


