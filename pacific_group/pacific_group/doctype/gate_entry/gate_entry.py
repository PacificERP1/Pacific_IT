# Copyright (c) 2023, Nestorbird and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class GateEntry(Document):
	pass
	


@frappe.whitelist()
def po_items(po_no):
	all_po_items=frappe.db.sql("""select item_code , description ,
			    if(received_qty,qty-received_qty,qty) qty , 
			    uom from `tabPurchase Order Item` 
			    where parent='{po_no}'  
			    group by name 
			    """.format(po_no=po_no),as_dict=1,debug=1)
	return all_po_items