# drop_columns_patch.py

import frappe

def execute():
    # Drop 'production_item' field in 'Work Order' table
    frappe.db.sql("""
        ALTER TABLE `tabWork Order`
        DROP COLUMN IF EXISTS production_item
    """)
