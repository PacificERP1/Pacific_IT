
__version__ = '0.0.1'

try:
    import erpnext
    from erpnext.controllers.taxes_and_totals import calculate_taxes_and_totals
    from erpnext.accounts.doctype.purchase_invoice.purchase_invoice import PurchaseInvoice
    from erpnext.stock.doctype.stock_entry.stock_entry import StockEntry
    from erpnext.manufacturing.doctype.job_card.job_card import  JobCard
    from erpnext.manufacturing.doctype.work_order import work_order
    from erpnext.manufacturing.doctype.production_plan import production_plan
    from erpnext.accounts.doctype.sales_invoice.sales_invoice import SalesInvoice
    from erpnext.stock.doctype.stock_ledger_entry.stock_ledger_entry import StockLedgerEntry
    from erpnext.stock import get_item_details as GetItemDetail
    from erpnext.stock.doctype.item_price.item_price import ItemPrice

    # Custom app files import
    from pacific_group.customisations.custom_taxes_and_totals import calculate_totals, get_gl_entries
    # from pacific_group.whitelisted_func.stock_entry import  add_to_stock_entry_detail
    from pacific_group.customisations.custom_job_card import custom_update_work_order , custom_create_job_card
    from pacific_group.customisations.production_plan import custom_get_material_request_items
    from pacific_group.customisations.sales_invoice import custom_get_gl_entries
    from pacific_group.customisations.stock_entry import custom_validate_item
    from pacific_group.customisations.custom_get_item_details import custom_get_price_list_rate_for , custom_get_item_price
    from pacific_group.customisations.custom_item_price import custom_check_duplicates

    # Functions Overriding
    calculate_taxes_and_totals.calculate_totals =  calculate_totals    
    PurchaseInvoice.get_gl_entries =  get_gl_entries

    # StockEntry.add_finished_goods = add_finished_goods
    # StockEntry.add_to_stock_entry_detail = add_to_stock_entry_detail

    JobCard.update_work_order= custom_update_work_order
    work_order.create_job_card=custom_create_job_card
    production_plan.get_material_request_items=custom_get_material_request_items
    SalesInvoice.get_gl_entries=custom_get_gl_entries
    StockLedgerEntry.validate_item=custom_validate_item
    GetItemDetail.get_price_list_rate_for=custom_get_price_list_rate_for
    GetItemDetail.get_item_price=custom_get_item_price
    ItemPrice.check_duplicates=custom_check_duplicates

except ImportError:
    pass