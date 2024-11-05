import frappe
from frappe.utils import flt, cint
from frappe import _

def validate(doc,event):
    sum_area=0.0
    sum_crate_weight=0.0
    unique_items = set()
    for packed_data in doc.items:
        if packed_data.get("crate"):
            if packed_data.get("crate") not in unique_items:
                sum_crate_weight += packed_data.get("custom_crate_weight")
                unique_items.add(packed_data.get("crate"))
        
        sum_area += packed_data.get("quantity")
        
        if packed_data.get("net_weight") == 0.0 and packed_data.get("custom_serial_no"):
            custom_weight = frappe.db.get_value("Serial No", packed_data.get("custom_serial_no"), "custom_weight")
            if custom_weight:
                packed_data.net_weight = flt(''.join(filter(str.isdigit, custom_weight)))
        
        if packed_data.get("custom_serial_no"):
            check_serial_number_usage(packed_data.get("custom_serial_no"), doc.name, packed_data.get("item_code"))

    doc.custom_net_area_sqmt = sum_area
    doc.gross_weight_pkg = doc.net_weight_pkg + sum_crate_weight  

def check_serial_number_usage(serial_no, current_packing_slip, item_code):
    existing_packing_slip = frappe.db.sql("""
        SELECT parent
        FROM `tabPacking Slip Item`
        WHERE parent != %s
        AND docstatus = 1
        AND item_code = %s
        AND custom_serial_no = %s
    """, (current_packing_slip, item_code, serial_no))

    if existing_packing_slip:
        frappe.throw(
            _("Serial No {0} has already been used in Packing Slip {1} for the same item.")
            .format(serial_no, existing_packing_slip[0][0]),
            exc=frappe.ValidationError
        )

    existing_purchase_receipt = frappe.db.sql("""
        SELECT parent
        FROM `tabPurchase Receipt Item`
        WHERE serial_no = %s AND item_code = %s AND docstatus = 1
    """, (serial_no, item_code))

    if existing_purchase_receipt:
        frappe.throw(
            _("Serial No {0} has already been used in Purchase Receipt {1} for the same item.")
            .format(serial_no, existing_purchase_receipt[0][0]),
            exc=frappe.ValidationError
        )
