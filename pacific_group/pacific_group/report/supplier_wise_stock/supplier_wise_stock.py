# Copyright (c) 2024, Nestorbird and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt

def execute(filters=None):
	columns, data = [], []
	columns, data = all_data(filters)
	return columns, data





def all_data(filters):
	columns = [
		{'label':'Supplier','width':200,'fieldname':'supplier','fieldtype':'Link','options':'Supplier'},
		{'label':'Item Code', 'width':200, 'fieldname':'item_code','fieldtype':'Link','options':'Item'},
		{'label':'Item Group', 'width':150, 'fieldname':'item_group'},
		{'label':'Warehouse', 'width':150, 'fieldname':'warehouse'},
		{'label':'Previous Qty', 'width':100, 'fieldname':'prev_qty'},
		{'label':'Change Qty', 'width':100, 'fieldname':'actual_qty'},
		{'label':'Balance Qty', 'width':100, 'fieldname':'qty'},
		{'label':'Batch', 'width':150, 'fieldname':'batch_no'},
		{'label':'Voucher Type', 'width':150, 'fieldname':'voucher_type'},
		{'label':'Voucher No', 'width':200, 'fieldname':'voucher_no','fieldtype':'Dynamic Link','options':'voucher_type'},
	]
	if filters.get("warehouse"):
		sle_entries=frappe.get_all("Stock Ledger Entry",{"docstatus":1,"is_cancelled":0,'warehouse':filters.get("warehouse"),"posting_date":["between", [filters.get("from_date"), filters.get("to_date")]],"voucher_type":["in",["Purchase Receipt","Stock Reconciliation","Stock Entry"]]},["name","voucher_type","voucher_no","batch_no","actual_qty","qty_after_transaction as qty","item_code","warehouse","creation","voucher_detail_no"],order_by='creation asc')
	else:
		sle_entries=frappe.get_all("Stock Ledger Entry",{"docstatus":1,"is_cancelled":0,"posting_date":["between", [filters.get("from_date"), filters.get("to_date")]],"voucher_type":["in",["Purchase Receipt","Stock Reconciliation","Stock Entry"]]},["name","voucher_type","voucher_no","batch_no","actual_qty","qty_after_transaction as qty","item_code","warehouse","creation","voucher_detail_no"],order_by='creation asc')
	data=[]
	for sle_data in sle_entries:
		supplier= "supplier" if sle_data.voucher_type=="Purchase Receipt" else "custom_supplier"
		if sle_data.voucher_type=="Stock Entry":
			vn_supplier=frappe.db.get_value("Stock Entry Detail",sle_data.voucher_detail_no,supplier)
		else:
			vn_supplier=frappe.db.get_value(sle_data.voucher_type,sle_data.voucher_no,supplier)
		# if vn_supplier:		
		item_group=frappe.db.get_value("Item",sle_data.item_code,"item_group")
		prev_qty=flt(sle_data.qty)-flt(sle_data.actual_qty)
		formatted_prev_qty = '{:.3f}'.format(prev_qty)
		sle_data['prev_qty'] = flt(formatted_prev_qty)
		sle_data['supplier']=vn_supplier
		sle_data['item_group']=item_group
		if filters.get("supplier") and not filters.get("item_code"):
			if filters.get("supplier")==sle_data['supplier']:
				data.append(sle_data)
		elif filters.get("item_code") and not filters.get("supplier"):
			if filters.get("item_code")==sle_data.item_code:
				data.append(sle_data)
		if filters.get("supplier") and filters.get("item_code"):
			if (filters.get("supplier")==sle_data['supplier']) and filters.get("item_code")==sle_data.item_code:
				data.append(sle_data)
		elif not filters.get("supplier") and not filters.get("item_code"):
			data.append(sle_data)				
	return columns , data