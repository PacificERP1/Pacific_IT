import frappe
from frappe.utils import flt

def validate(doc,event):
    sum_area=0.0
    sum_crate_weight=0.0
    unique_items = set()
    for packed_data in doc.items:
        if packed_data.get("crate"):
            if packed_data.get("crate") not in unique_items:
                sum_crate_weight = sum_crate_weight + packed_data.get("custom_crate_weight")
                unique_items.add(packed_data.get("crate"))
        sum_area= sum_area + packed_data.get("quantity")
        if (packed_data.get("net_weight")==0.0) and packed_data.get("custom_serial_no"):
            custom_weight=frappe.db.get_value("Serial No",packed_data.get("custom_serial_no"),"custom_weight")
            if custom_weight:
                packed_data.net_weight=flt(''.join(filter(str.isdigit, custom_weight)))
    doc.custom_net_area_sqmt=sum_area
    doc.gross_weight_pkg= doc.net_weight_pkg + sum_crate_weight  