import frappe
from erpnext.accounts.utils import get_account_currency
from frappe.utils import flt

def validate(doc,event):
    if doc.custom_igst_18:
        doc.custom_gst_amt_of_this_inv=(doc.base_grand_total)*(18/100)
    else:
        doc.custom_gst_amt_of_this_inv=0


def custom_get_gl_entries(self, warehouse_account=None):
    from erpnext.accounts.general_ledger import merge_similar_entries

    gl_entries = []

    self.make_customer_gl_entry(gl_entries)

    self.make_tax_gl_entries(gl_entries)
    self.make_internal_transfer_gl_entries(gl_entries)

    self.make_item_gl_entries(gl_entries)
    self.make_precision_loss_gl_entry(gl_entries)
    self.make_discount_gl_entries(gl_entries)

    # merge gl entries before adding pos entries
    gl_entries = merge_similar_entries(gl_entries)

    self.make_loyalty_point_redemption_gle(gl_entries)
    self.make_pos_gl_entries(gl_entries)

    self.make_write_off_gl_entry(gl_entries)
    self.make_gle_for_rounding_adjustment(gl_entries)
    other_gl_entries(self,gl_entries)

    return gl_entries
def other_gl_entries(self,gl_entries):
    for tax in self.get("services_items"):
        if tax.get("service_charges"):

            account_currency = get_account_currency(tax.get("account_head"))
            if account_currency != self.currency:
                amount, base_amount = flt(tax.get("service_charges"))*self.conversion_rate,flt(tax.get("service_charges"))*self.conversion_rate
            else:
                amount, base_amount = flt(tax.get("service_charges")),flt(tax.get("service_charges"))
            gl_entries.append(
                self.get_gl_dict(
                    {
                        "account": tax.account_head,
                        "against": self.customer,
                        "credit": flt(base_amount),
                        "credit_in_account_currency": (
                            flt(base_amount)
                            if account_currency == self.currency
                            else flt(amount, base_amount)
                        ),
                        "cost_center": self.items[0].cost_center,
                    },
                    account_currency,
                    item=tax,
                )
            )
