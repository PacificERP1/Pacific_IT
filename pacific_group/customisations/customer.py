import frappe

def after_insert(doc,event):
    if doc.lead_name:
        frappe.db.set_value("Quotation",{"quotation_to":"Lead","party_name":doc.lead_name},{"custom_is_new_customer":1})