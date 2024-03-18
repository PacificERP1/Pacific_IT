import frappe

def validate(doc,event):
    if doc.custom_igst_18:
        doc.custom_gst_amt_of_this_inv=(doc.base_grand_total)*(18/100)
    else:
        doc.custom_gst_amt_of_this_inv=0  