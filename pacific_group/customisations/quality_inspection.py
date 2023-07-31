import frappe

def on_submit(doc,event):
    if (doc.reference_type in ("Purchase Receipt","Purchase Invoice","Stock Entry")) and (doc.reference_name):
        refrence_doc=frappe.get_doc(doc.reference_type,doc.reference_name)
        for item in refrence_doc.items:
            if item.item_code==doc.item_code:
                if doc.reference_type in ("Purchase Receipt","Purchase Invoice"):
                    item.rejected_qty=item.qty-doc.sample_size
                    item.qty=doc.sample_size
                else:
                    item.qty=doc.sample_size
        refrence_doc.save()