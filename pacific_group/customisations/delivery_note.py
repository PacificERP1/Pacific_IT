import frappe

def on_submit(doc,event):
    list_packing_qty=list(map(lambda x : x.get("packed_qty"),doc.items))
    if sum(list_packing_qty) < doc.total_qty :
        frappe.throw("Please create packing slip for this dilvery note")