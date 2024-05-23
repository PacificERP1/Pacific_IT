# Copyright (c) 2023, Nestorbird and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt
from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt,set_missing_values
from frappe.model.mapper import get_mapped_doc

class GateEntry(Document):
	def validate (self):
		for item_data in self.items:
			if flt(item_data.get("po_qty"))< flt(item_data.get("item_qty")):
				frappe.throw(f"Item qty can't be more then PO qty")
	


@frappe.whitelist()
def po_items(po_no):
	all_po_items=frappe.db.sql("""select name,item_code , description ,
			    if(received_qty,qty-received_qty,qty) qty , 
			    uom from `tabPurchase Order Item` 
			    where parent='{po_no}'  
			    group by name 
			    """.format(po_no=po_no),as_dict=1,debug=1)
	return all_po_items

@frappe.whitelist()
def create_purchase_receipt(source_name,ge,target_doc=None):
	def update_item(obj, target, source_parent):
		gei=frappe.get_doc("Gate Entry Item",{"po_item_name":obj.name,"item_code":obj.item_code,"po_no":obj.parent,"parent":ge})
		target.qty = flt(gei.item_qty)
		target.stock_qty = (flt(gei.item_qty)) * flt(obj.conversion_factor)
		target.amount = (flt(gei.item_qty)) * flt(obj.rate)
		target.base_amount = (
			(flt(gei.item_qty)) * flt(obj.rate) * flt(source_parent.conversion_rate)
		)

	doc = get_mapped_doc(
		"Purchase Order",
		source_name,
		{
			"Purchase Order": {
				"doctype": "Purchase Receipt",
				"field_map": {"supplier_warehouse": "supplier_warehouse"},
				"validation": {
					"docstatus": ["=", 1],
				},
			},
			"Purchase Order Item": {
				"doctype": "Purchase Receipt Item",
				"field_map": {
					"name": "purchase_order_item",
					"parent": "purchase_order",
					"bom": "bom",
					"material_request": "material_request",
					"material_request_item": "material_request_item",
				},
				"postprocess": update_item,
				"condition": lambda doc: abs(doc.received_qty) < abs(doc.qty)
				and doc.delivered_by_supplier != 1,
			},
			"Purchase Taxes and Charges": {"doctype": "Purchase Taxes and Charges", "add_if_empty": True},
		},
		target_doc,
		set_missing_values,
	)

	doc.set_onload("ignore_price_list", True)

	return doc

