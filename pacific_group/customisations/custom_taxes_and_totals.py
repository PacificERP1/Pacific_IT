from frappe.utils import flt    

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
    
