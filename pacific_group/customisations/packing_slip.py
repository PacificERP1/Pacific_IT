import frappe
from frappe.utils import flt, cint
from frappe import _

class SerialNoWarehouseError(frappe.ValidationError): pass

def validate(doc, event):
    sum_area = 0.0
    sum_crate_weight = 0.0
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
    stock_entries = frappe.db.sql("""
        SELECT warehouse, actual_qty
        FROM `tabStock Ledger Entry`
        WHERE serial_no = %s
        AND item_code = %s
        AND is_cancelled = 0
    """, (serial_no, item_code), as_dict=True)

    if not stock_entries:
        frappe.throw(_("Serial No {0} does not exist in stock for item {1}.").format(serial_no, item_code))