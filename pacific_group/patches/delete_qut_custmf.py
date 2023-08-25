import frappe


def execute():
    frappe.db.sql("""ALTER TABLE `tabQuotation Item` DROP COLUMN IF EXISTS finish , DROP COLUMN IF EXISTS thick , DROP COLUMN IF EXISTS no_s, DROP COLUMN IF EXISTS area""") 
