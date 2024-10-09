import frappe
import json
from frappe import _
from frappe.utils import cint, flt
from frappe.model.mapper import get_mapped_doc
from erpnext.controllers.item_variant import ItemTemplateCannotHaveStock
from collections import defaultdict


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
	delivery_note_data=frappe.get_all("Delivery Note Item",{"parent":source_name,"parenttype":"Delivery Note"},["item_code","batch_no","serial_no","packed_qty"])
	delivery_note_data=merged_data(delivery_note_data)
	for item in items:
		for i in range(int(item.get('qty'))):
			doclist.append('items',{
				"item_code":item.get('item_code'),
				"quantity":item.get('quantity')/item.get('qty'),
				"qty":1,
				'description' : item.get('description'),
				"dn_detail":item.get('dn_detail'),
				"batch_no":item.get('batch_no'),
				"custom_serial_no":get_serial_no(item.get('item_code'),item.get('batch_no'),delivery_note_data) if delivery_note_data and item.get('batch_no') else ""
			})			
	return doclist


from erpnext.stock.doctype.batch.batch import get_batch_qty
@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_supplier(doctype, txt, searchfield, start, page_len, filters):
	condition=""
	condition1=""
	batch_condition = ""
	batch_list = frappe.get_all("Batch",{"batch_qty":["!=",0],"item":filters.get("item_code")},'name')
	filter_batch_list =[]
	for batch_data in batch_list:
		stock_qty = get_batch_qty(batch_no=batch_data.name, warehouse=filters.get("warehouse"), item_code=filters.get("item_code"))
		if stock_qty > 0.0:
			filter_batch_list.append(batch_data.name)

	if len(filter_batch_list)>1:
		filter_batch_list = tuple(filter_batch_list)
	elif (filter_batch_list) == 1:
		filter_batch_list=str(tuple(filter_batch_list))[:-2]+")"
	if filter_batch_list:
		batch_condition = "AND b.name in {filter_batch_list} ".format(filter_batch_list = filter_batch_list)


	if txt:
		condition = condition + "AND pri.batch_no LIKE '%{0}%'".format(txt)
		condition1 = condition1 + "AND sri.batch_no LIKE '%{0}%'".format(txt)
	get_data = frappe.db.sql("""
		SELECT pri.batch_no 
        FROM `tabPurchase Receipt` pr
        INNER JOIN `tabPurchase Receipt Item` pri ON pri.parent = pr.name
        INNER JOIN `tabBatch` b ON pri.batch_no = b.name
        WHERE pri.parenttype = 'Purchase Receipt' 
        AND pr.docstatus = 1 
        AND pri.item_code = '{item_code}' 
        AND pri.warehouse = '{warehouse}' 
        AND pr.supplier = '{supplier}' 
        {batch_condition}
        {condition} 
        GROUP BY pri.batch_no
    """.format(warehouse=filters.get("warehouse"),item_code=filters.get("item_code"),supplier=filters.get("supplier"),batch_condition=batch_condition,condition=condition))
	get_stock = frappe.db.sql("""
		SELECT sri.batch_no 
        FROM `tabStock Reconciliation Item` sri 
        INNER JOIN `tabStock Reconciliation` sr ON sri.parent = sr.name 
        INNER JOIN `tabBatch` b ON sri.batch_no = b.name
        WHERE sr.docstatus = 1 
        AND sri.warehouse = '{warehouse}' 
        AND sr.custom_supplier = '{supplier}' 
        AND sri.item_code = '{item_code}' 
        {batch_condition}
        {condition1} 
        GROUP BY sri.batch_no
	""".format(
		warehouse=filters.get("warehouse"),
		item_code=filters.get("item_code"),
		supplier=filters.get("supplier"),
		batch_condition= batch_condition,
		condition1=condition1
	))
	for data in get_stock:
		if data not in get_data:
			get_data=get_data+ (data,)


	return get_data


def custom_validate_item(self):
	item_det = frappe.db.sql(
		"""select name, item_name, has_batch_no, docstatus,
		is_stock_item, has_variants, stock_uom, create_new_batch
		from tabItem where name=%s""",
		self.item_code,
		as_dict=True,
	)

	if not item_det:
		frappe.throw(_("Item {0} not found").format(self.item_code))

	item_det = item_det[0]

	if item_det.is_stock_item != 1:
		frappe.throw(_("Item {0} must be a stock Item").format(self.item_code))

	# check if batch number is valid
	if item_det.has_batch_no == 1:
		batch_item = (
			self.item_code
			if self.item_code == item_det.item_name
			else self.item_code + ":" + item_det.item_name
		)
		if not self.batch_no:
			frappe.throw(_("Batch number is mandatory for Item {0}").format(batch_item))	
		elif not frappe.db.get_value("Batch", {"item": self.item_code, "name": self.batch_no}):
			if self.voucher_type=="Stock Entry":
				if frappe.db.get_value("Stock Entry",self.voucher_no,"purpose")!="Repack":
					frappe.throw(
						_("{0} is not a valid Batch Number for Item {1}").format(self.batch_no, batch_item)
					)
			elif self.voucher_type !="Delivery Note":	
				if frappe.db.get_value("Stock Entry",self.voucher_no,"purpose")!="Repack":
					frappe.throw(
						_("{0} is not a valid Batch Number for Item {1}").format(self.batch_no, batch_item)
					)

	elif item_det.has_batch_no == 0 and self.batch_no and self.is_cancelled == 0:
		frappe.throw(_("The Item {0} cannot have Batch").format(self.item_code))

	if item_det.has_variants:
		frappe.throw(
			_("Stock cannot exist for Item {0} since has variants").format(self.item_code),
			ItemTemplateCannotHaveStock,
		)

	self.stock_uom = item_det.stock_uom


def extract_serial_numbers(data):
    serial_numbers = [s.strip() for s in data.split('\n') if s.strip()]
    return serial_numbers


def get_serial_no(item_code,batch,delevered_data):
	filtered_data = [item for item in delevered_data if item.get('item_code') == item_code and item.get('batch_no') == batch]
	if filtered_data:
		current_qty=filtered_data[0]["next_serial_no"]
		filtered_data[0]["next_serial_no"]=current_qty+1
		return filtered_data[0]["serial_no"][current_qty]

def merged_data(delivery_data):
	grouped_data = defaultdict(list)
	for item in delivery_data:
		key = (item['item_code'], item['batch_no'])
		grouped_data[key].append(item)

	merged_data = []
	for key, items in grouped_data.items():
		if len(items) == 1:
			serial_list_str=items[0]["serial_no"]
			items[0]["next_serial_no"]=0
			items[0]["serial_no"]=extract_serial_numbers(serial_list_str)
			merged_data.append(items[0])
			
		else:
			merged_serial_no = []
			for item in items:
				serial_list=[s.strip() for s in item['serial_no'].split('\n') if s.strip()]
				merged_serial_no.extend(serial_list)
			merged_item = {
				'item_code': key[0],
				'batch_no': key[1],
				'serial_no': merged_serial_no,
				'next_serial_no':0,
				'packed_qty': items[0]['packed_qty']
			}
			merged_data.append(merged_item)
	return merged_data

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_supplier_list(doctype, txt, searchfield, start, page_len, filters):
	ledger_list=frappe.get_all("Stock Ledger Entry",{"item_code":filters.get("item_code"),"voucher_type":["in",["Stock Reconciliation","Purchase Receipt"]]},["voucher_type","voucher_no","warehouse"],group_by="voucher_no")
	supplier_list=[]
	for data in ledger_list:
		new_tuple=[]
		supplier_field= "supplier" if data.voucher_type=="Purchase Receipt" else "custom_supplier"
		if txt:
			supplier=frappe.db.get_value(data.voucher_type,{supplier_field: ['like', f'%{txt}%'],"name":data.voucher_no},supplier_field)
		else:
			supplier=frappe.db.get_value(data.voucher_type,data.voucher_no,supplier_field)
		if supplier:
			new_tuple.append(supplier)
			supplier_list.append(tuple(new_tuple))
	return tuple(supplier_list)	



@frappe.whitelist()
def get_transfer_items(transfer_entry,filtered_item):
	filtered_item = frappe.parse_json(filtered_item)
	transfer_entry_doc=frappe.get_doc("Stock Entry",transfer_entry)
	transfer_items=[]
	item_dict={}
	for data in transfer_entry_doc.items:
		item_dict={
			"item_code":data.get("item_code"),
			"qty":data.get("qty"),
			"basic_rate":data.get("basic_rate"),
			"custom_supplier":data.get("custom_supplier"),
			"batch_no":data.get("batch_no"),
			"t_warehouse":data.get("t_warehouse"),
			"stock_uom":data.get("stock_uom"),
			"uom":data.get("uom"),
			"valuation_rate":data.get("valuation_rate"),
			"is_t_warehouse":0,
			"conversion_factor":data.get("conversion_factor"),
			"custom_wo_qty":data.get("custom_wo_qty"),
			"is_finished_item":data.get("is_finished_item"),
			"is_scrap_item":data.get("is_scrap_item"),
			"item_name":data.get("item_name"),
			"item_group":data.get("item_group"),
			"description":data.get("description"),
			"has_batch_no":data.get("has_batch_no"),
			"actual_qty":data.get("actual_qty"),
			"cost_center":data.get("cost_center"),
			"expense_account":data.get("expense_account"),
			"has_serial_no":data.get("has_serial_no"),
			"transfer_qty":data.get("transfer_qty")
		}
		transfer_items.append(item_dict)
	for filter_data in filtered_item:
		item_dict={
			"item_code":filter_data.get("item_code"),
			"qty":filter_data.get("qty"),
			"basic_rate":filter_data.get("basic_rate"),
			"stock_uom":filter_data.get("stock_uom"),
			"uom":filter_data.get("uom"),
			"t_warehouse":filter_data.get("t_warehouse"),
			"is_t_warehouse":1,
			"valuation_rate":filter_data.get("valuation_rate"),
			"conversion_factor":filter_data.get("conversion_factor"),
			"custom_wo_qty":filter_data.get("custom_wo_qty"),
			"is_finished_item":filter_data.get("is_finished_item"),
			"is_scrap_item":filter_data.get("is_scrap_item"),
			"item_name":filter_data.get("item_name"),
			"item_group":filter_data.get("item_group"),
			"description":filter_data.get("description"),
			"serial_no":filter_data.get("serial_no"),
			"has_batch_no":filter_data.get("has_batch_no"),
			"has_serial_no":filter_data.get("has_serial_no"),
			"actual_qty":filter_data.get("actual_qty"),
			"cost_center":filter_data.get("cost_center"),
			"expense_account":filter_data.get("expense_account"),
			"transfer_qty":filter_data.get("transfer_qty"),
			"batch_no":filter_data.get("batch_no")
		}
		transfer_items.append(item_dict)
		
	return {"transfer_items":transfer_items,"posting_date":transfer_entry_doc.posting_date}