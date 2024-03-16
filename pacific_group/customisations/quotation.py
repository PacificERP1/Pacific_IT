import frappe
from frappe.model.mapper import get_mapped_doc

@frappe.whitelist()
def make_customer(source_id,target_doc=None,ignore_permissions=False):
    def set_missing_values(source, target):
        if source.company_name:
            target.customer_type = "Company"
            target.customer_name = source.company_name
        else:
            target.customer_type = "Individual"
            target.customer_name = source.lead_name

        target.customer_group = frappe.db.get_default("Customer Group")
    doclist = get_mapped_doc(
    "Lead",
    source_id,
    {
        "Lead": {
            "doctype": "Customer",
            "field_map": {
                "name": "lead_name",
                "company_name": "customer_name",
                "contact_no": "phone_1",
                "fax": "fax_1",
            },
            "field_no_map": ["disabled"],
        }
    },
    target_doc,
    set_missing_values,
    ignore_permissions=ignore_permissions,
	)
    return doclist
