import frappe


def execute():
    frappe.db.sql("""ALTER TABLE `tabSales Order Item` DROP COLUMN IF EXISTS colour_name , DROP COLUMN IF EXISTS finish , DROP COLUMN IF EXISTS thick_ness, DROP COLUMN IF EXISTS size, DROP COLUMN IF EXISTS no_s, DROP COLUMN IF EXISTS area""") 
