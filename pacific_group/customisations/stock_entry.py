import frappe
import json

@frappe.whitelist()
def get_order_info(doc):
    doc = json.loads(doc)
    received_qty, bags_qty = frappe.db.get_value("Purchase Receipt Item",{"item_code": doc["item_code"],"purchase_order":doc["order_number"]},["received_qty","bags_qty"])
    qty_bag_wise = received_qty/bags_qty
    return qty_bag_wise