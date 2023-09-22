import frappe
import json
from frappe.utils import cint, flt
from frappe.model.mapper import get_mapped_doc

@frappe.whitelist()
def get_order_info(doc):
    doc = json.loads(doc)
    received_qty, bags_qty = frappe.db.get_value("Purchase Receipt Item",{"item_code": doc["item_code"],"purchase_order":doc["order_number"]},["received_qty","bags_qty"])
    qty_bag_wise = received_qty/bags_qty
    return qty_bag_wise


@frappe.whitelist()
def make_packing_slip(source_name, target_doc=None):
	def set_missing_values(source, target):
		target.run_method("set_missing_values")

	def update_item(obj, target, source_parent):
		target.qty = flt(obj.qty) - flt(obj.packed_qty)

	doclist = get_mapped_doc(
		"Delivery Note",
		source_name,
		{
			"Delivery Note": {
				"doctype": "Packing Slip",
				"field_map": {"name": "delivery_note", "letter_head": "letter_head"},
				"validation": {"docstatus": ["=", 0]},
			},
			"Delivery Note Item": {
				"doctype": "Packing Slip Item",
				"field_map": {
					"item_code": "item_code",
					"item_name": "item_name",
					"batch_no": "batch_no",
					"description": "description",
					"qty": "qty",
					"stock_uom": "stock_uom",
					"name": "dn_detail",
				},
				"postprocess": update_item,
				"condition": lambda item: (
					not frappe.db.exists("Product Bundle", {"new_item_code": item.item_code})
					and flt(item.packed_qty) < flt(item.qty)
				),

			},
			"Packed Item": {
				"doctype": "Packing Slip Item",
				"field_map": {
					"item_code": "item_code",
					"item_name": "item_name",
					"batch_no": "batch_no",
					"description": "description",
					"qty": "qty",
					"name": "pi_detail",
				},
				"postprocess": update_item,
				"condition": lambda item: (flt(item.packed_qty) < flt(item.qty)),
			},
		},
		target_doc,
		set_missing_values,
	)

	items = doclist.items
	doclist.items = []
	for item in items:
		for i in range(int(item.get('qty'))):
			doclist.append('items',{
				"item_code":item.get('item_code'),
				"quantity":item.get('quantity')/item.get('qty'),
				"qty":1,
				'description' : item.get('description'),
				"dn_detail":item.get('dn_detail'),
			})
	print(doclist.as_dict())

	return doclist