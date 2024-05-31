from frappe.utils import flt   
import erpnext
from erpnext.accounts.general_ledger import (
	merge_similar_entries,
)

def calculate_totals(self):
    if self.doc.get("taxes"):
        self.doc.grand_total = flt(self.doc.get("taxes")[-1].total) + flt(self.doc.rounding_adjustment)
    else:
        self.doc.grand_total = flt(self.doc.net_total)

    service_total = 0    
    if self.doc.get("services_items"):  # add this condition functionality for add service charges in doctype purchase etc
        for item in self.doc.get('services_items'):
            if item.get('service_charges'):
                service_total += flt(item.get('service_charges'))
        self.doc.grand_total += service_total

    if self.doc.get("taxes"):   
        self.doc.total_taxes_and_charges = flt(
            self.doc.grand_total - self.doc.net_total - flt(self.doc.rounding_adjustment),
            self.doc.precision("total_taxes_and_charges"),
        )
    else:
        self.doc.total_taxes_and_charges = 0.0
    
    # if service_total:
    #     self.doc.total_taxes_and_charges += service_total # add this line for taxes column value
    
    self._set_in_company_currency(self.doc, ["total_taxes_and_charges", "rounding_adjustment"])

    if self.doc.doctype in [
        "Quotation",
        "Sales Order",
        "Delivery Note",
        "Sales Invoice",
        "POS Invoice",
    ]:
        self.doc.base_grand_total = (
            flt(self.doc.grand_total * self.doc.conversion_rate, self.doc.precision("base_grand_total"))
            if self.doc.total_taxes_and_charges
            else self.doc.base_net_total
        )
    else:
        self.doc.taxes_and_charges_added = self.doc.taxes_and_charges_deducted = 0.0
        for tax in self.doc.get("taxes"):
            if tax.category in ["Valuation and Total", "Total"]:
                if tax.add_deduct_tax == "Add":
                    self.doc.taxes_and_charges_added += flt(tax.tax_amount_after_discount_amount)
                else:
                    self.doc.taxes_and_charges_deducted += flt(tax.tax_amount_after_discount_amount)

        self.doc.round_floats_in(self.doc, ["taxes_and_charges_added", "taxes_and_charges_deducted"])

        self.doc.base_grand_total = (
            flt(self.doc.grand_total * self.doc.conversion_rate)
            if (self.doc.taxes_and_charges_added or self.doc.taxes_and_charges_deducted)
            else self.doc.base_net_total
        )

        self._set_in_company_currency(
            self.doc, ["taxes_and_charges_added", "taxes_and_charges_deducted"]
        )

    self.doc.round_floats_in(self.doc, ["grand_total", "base_grand_total"])

    self.set_rounded_total()
    

def get_gl_entries(self, warehouse_account=None):
		self.auto_accounting_for_stock = erpnext.is_perpetual_inventory_enabled(self.company)
		if self.auto_accounting_for_stock:
			self.stock_received_but_not_billed = self.get_company_default("stock_received_but_not_billed")
            ### expenses_included_in_valuation is not available in erpnext next 14.60 versions
			# self.expenses_included_in_valuation = self.get_company_default("expenses_included_in_valuation")
		else:
			self.stock_received_but_not_billed = None
			self.expenses_included_in_valuation = None

		self.negative_expense_to_be_booked = 0.0
		gl_entries = []

		self.make_supplier_gl_entry(gl_entries)
		self.make_item_gl_entries(gl_entries)
		self.make_precision_loss_gl_entry(gl_entries)
		make_services_charges_gl_entry(self, gl_entries)

		if self.check_asset_cwip_enabled():
			self.get_asset_gl_entry(gl_entries)

		self.make_tax_gl_entries(gl_entries)
		self.make_internal_transfer_gl_entries(gl_entries)

		gl_entries = make_regional_gl_entries(gl_entries, self)

		gl_entries = merge_similar_entries(gl_entries)

		self.make_payment_gl_entries(gl_entries)
		self.make_write_off_gl_entry(gl_entries)
		self.make_gle_for_rounding_adjustment(gl_entries)
		return gl_entries



def make_services_charges_gl_entry(self, gl_entries):

		for service in self.get("services_items"):
			if service.get('service_charges'):
				gl_entries.append(
					self.get_gl_dict({
						"account" : service.get('account_head'),
						"against": self.supplier,
						"cost_center" : self.cost_center or "Main - PESPL",
						"project": self.project,
						"remarks": self.get("remarks"),
						"debit ": flt(service.get('service_charges')),
						"credit": - flt(service.get('service_charges'))
						# "is_opening": item_row.get("is_opening") or self.get("is_opening") or "No",
					})
				)
                        
@erpnext.allow_regional
def make_regional_gl_entries(gl_entries, doc):
	return gl_entries