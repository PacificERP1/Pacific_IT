
import frappe
from frappe import _

def validate(doc, method):
    doc.name=doc.custom_customer_id
    doc.save()
