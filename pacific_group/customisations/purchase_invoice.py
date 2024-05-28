import frappe
from frappe import _

def set_mode_of_transport(doc, method):    
    if doc.custom_mode_of_transport:
        doc.mode_of_transport = doc.custom_mode_of_transport
