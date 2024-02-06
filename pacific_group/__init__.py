
__version__ = '0.0.1'

# class function overide
from erpnext.controllers.taxes_and_totals import calculate_taxes_and_totals
from erpnext.accounts.doctype.purchase_invoice.purchase_invoice import PurchaseInvoice
from  erpnext.stock.doctype.stock_entry.stock_entry import StockEntry

# Custom app files import
from pacific_group.customisations.custom_taxes_and_totals import calculate_totals, get_gl_entries
from pacific_group.whitelisted_func.stock_entry import add_finished_goods, add_to_stock_entry_detail


# Functions Overriding
calculate_taxes_and_totals.calculate_totals =  calculate_totals    
PurchaseInvoice.get_gl_entries =  get_gl_entries

StockEntry.add_finished_goods = add_finished_goods
StockEntry.add_finished_goods = add_to_stock_entry_detail



