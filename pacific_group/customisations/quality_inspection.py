import frappe
import json
from frappe.utils import flt
from frappe import _

def on_submit(doc,event):
    if (doc.reference_type in ("Purchase Receipt","Purchase Invoice","Stock Entry")) and (doc.reference_name):
        refrence_doc=frappe.get_doc(doc.reference_type,doc.reference_name)
        for item in refrence_doc.items:
            if item.item_code==doc.item_code:
                if doc.reference_type in ("Purchase Receipt","Purchase Invoice"):
                    item.rejected_qty=item.qty-doc.sample_size
                    item.qty=doc.sample_size
                    bag_no = ",".join(str(i.get('idx')) for i in doc.readings if i.get('item_status')=="Yes")
                    item.accepted_bags_no = str(bag_no)
                else:
                    item.qty=doc.sample_size
        refrence_doc.save()   


@frappe.whitelist()
def quality_check(doctype, docname, items):
    if isinstance(items, str):
        items = json.loads(items)
    
    inspections = []
    for item in items:
        readings=[]
        received=0.0
        if flt(item.get("sample_size")) > flt(item.get("qty")):
                frappe.throw(
                    _(
                        "{item_name}'s Sample Size ({sample_size}) cannot be greater than the Accepted Quantity ({accepted_quantity})"
                    ).format(
                        item_name=item.get("item_name"),
                        sample_size=item.get("sample_size"),
                        accepted_quantity=item.get("qty"),
                    )
                )     
        if (doctype == "Purchase Receipt") and (docname):
            refrence_doc = frappe.get_doc(doctype ,docname)
            for i in refrence_doc.items:
                if i.item_code==item.get("item_code"):
                    print(i.received_qty,"received_qty")
                    received=i.received_qty
                    for j in range(int(i.bags_qty)):
                        readings.append({
                            "bag_weight" : flt(i.received_qty) / flt(i.bags_qty),
                        })        
        print(received)                
        quality_inspection = frappe.get_doc(
                {
                    "doctype": "Quality Inspection",
                    "inspection_type": "Incoming",
                    "inspected_by": frappe.session.user,
                    "reference_type": doctype,
                    "reference_name": docname,
                    "sample_size":received,
                    "item_code": item.get("item_code"),
                    "description": item.get("description"),
                    "item_serial_no": item.get("serial_no").split("\n")[0] if item.get("serial_no") else None,
                    "batch_no": item.get("batch_no"),
                    "readings":readings
                }
            ).insert(ignore_mandatory = True)
        inspections.append(quality_inspection.name)
    
    return inspections