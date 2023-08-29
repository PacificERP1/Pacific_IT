import frappe

def execute():
    frappe.db.sql("ALTER TABLE `tabPurchase Receipt Item` MODIFY COLUMN `accepted_bags_no` VARCHAR(2000)")