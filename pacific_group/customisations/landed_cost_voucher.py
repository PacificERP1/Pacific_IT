import frappe

def landed_cost_entry(doc, method):
    if doc.doctype=="Purchase Receipt":
        if doc.gate_entry:
            if not frappe.db.exists("Gate Entry",{"inward_no":doc.name}):
                frappe.db.set_value("Gate Entry",doc.gate_entry,{"inward_no":doc.name,"inward_date": doc.posting_date})
    data=[]
    for s_table in doc.services_items:

        for tax in doc.taxes:
            if s_table.account_head==tax.account_head:
                filtered_data={
                    "account_head":tax.account_head,
                    "description":tax.description,
                    "service_price":s_table.service_charges
                }
                data.append(filtered_data)
    if data:                               
        create_doc(data,doc.name,doc.doctype, doc.supplier,doc.grand_total)

def create_doc(data,reference_name,reference_doctype,supplier,grand_total):
    new_doc = frappe.new_doc("Landed Cost Voucher")
    new_doc.distribute_charges_based_on="Amount"
    new_doc.append("purchase_receipts",{
        "receipt_document_type":reference_doctype,
        "receipt_document":reference_name,
        "supplier" : supplier,
        "grand_total" : grand_total
        
    })
    for tax_data in data:
        new_doc.append("taxes",{
            "expense_account" : tax_data["account_head"],
            "description":tax_data["description"],
            "amount":tax_data["service_price"]
        })
    new_doc.insert(ignore_permissions=True)
    new_doc.submit()
