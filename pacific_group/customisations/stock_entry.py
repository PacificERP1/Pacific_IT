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
			
	return doclist


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_supplier(doctype, txt, searchfield, start, page_len, filters):
	condition=""
	if txt:
		condition = condition + "AND pr.supplier LIKE '%{0}%'".format(txt)
	get_data = frappe.db.sql("""
		SELECT pr.supplier 
		FROM `tabPurchase Receipt` pr, `tabPurchase Receipt Item` pri, `tabBatch` bt 
		WHERE bt.name = pri.batch_no 
		AND pri.parenttype = 'Purchase Receipt' 
		AND pr.docstatus = 1 
		AND pri.parent = pr.name 
		AND bt.name = '{batch_no}' 
		{condition} 
		GROUP BY pr.supplier
	""".format(batch_no=filters.get("batch_no"),condition=condition))


	return get_data