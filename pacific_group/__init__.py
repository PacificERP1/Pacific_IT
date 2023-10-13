
__version__ = '0.0.1'

# class function overide
from erpnext.controllers.taxes_and_totals import calculate_taxes_and_totals
from erpnext.accounts.doctype.purchase_invoice.purchase_invoice import PurchaseInvoice

# Custom app files import
from pacific_group.customisations.custom_taxes_and_totals import calculate_totals, get_gl_entries

# Functions Overriding
calculate_taxes_and_totals.calculate_totals =  calculate_totals    
PurchaseInvoice.get_gl_entries =  get_gl_entries    
