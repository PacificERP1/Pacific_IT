import frappe
from frappe.utils import flt, cint
from frappe import _

class SerialNoWarehouseError(frappe.ValidationError): pass

def validate(doc, event):
    sum_area = 0.0
    sum_crate_weight = 0.0
    sum_net_weight = 0.0 
    unique_items = set()
    
    for packed_data in doc.items:
        if packed_data.get("crate"):
            if packed_data.get("crate") not in unique_items:
                sum_crate_weight += packed_data.get("custom_crate_weight")
                unique_items.add(packed_data.get("crate"))

        sum_area += packed_data.get("quantity")

        sum_net_weight += packed_data.get("net_weight")
        if packed_data.get("net_weight") == 0.0 and packed_data.get("custom_serial_no"):
            custom_weight = frappe.db.get_value("Serial No", packed_data.get("custom_serial_no"), "custom_weight")
            if custom_weight:
                packed_data.net_weight = flt(''.join(filter(str.isdigit, custom_weight)))

        if packed_data.get("custom_serial_no"):
            check_serial_number_stock(packed_data.get("custom_serial_no"), packed_data.get("item_code"))

    for sample_data in doc.custom_sample_items:
        sum_net_weight += sample_data.get("net_weight", 0.0)

    doc.custom_net_area_sqmt = sum_area
    doc.net_weight_pkg = sum_net_weight 
    doc.gross_weight_pkg = doc.net_weight_pkg + sum_crate_weight


def check_serial_number_stock(serial_no, item_code):
    serial_no_status = frappe.db.get_value("Serial No",{"name":serial_no,"item_code":item_code},"status")
    if serial_no_status != "Active":
        frappe.throw(_("Serial No {0} does not exist in stock for item {1}.").format(serial_no, item_code))