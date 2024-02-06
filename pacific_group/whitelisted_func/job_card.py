import frappe

@frappe.whitelist()
def update_item_names(docname):
    job_card = frappe.get_doc('Job Card', docname)
    for item in job_card.get('items'):
        # Your logic to update the item_name field goes here
        # For example, you can set it to a new value
        item.item_name = 'Updated Item Name'
    
    # Save the updated document
    job_card.save()

    return True 


