import frappe
from frappe import _

def validate(doc, method):
    inspection_required = False

    for item in doc.items:
        inspection_value = frappe.db.get_value('Item', item.item_code, 'inspection_required_before_purchase')

        if inspection_value:
            inspection_required = True
            break  

    doc.custom_inspection_required_before_purchase = 1 if inspection_required else 0
