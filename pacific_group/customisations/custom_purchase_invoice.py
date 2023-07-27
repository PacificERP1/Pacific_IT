import frappe
from frappe.utils import flt

@frappe.whitelist()
def services_charges(row, item, company):
    row = frappe.parse_json(row)
    item = frappe.parse_json(item)

    doc_item = frappe.get_doc('Item', row.service_item)
    com  = frappe.db.get_value('Company', company, 'abbr')
    Services_charge = "Freight and Forwarding Charges "+ "- " + com
    if doc_item.tax_type == 'Dynamic Tax':

        tax_tem = []
        for i in item:
            tax_tem.append(i.get('item_tax_template'))

        if len(tax_tem) >1:
            data = frappe.db.sql('''Select min(itd.tax_rate) as min, max(itd.tax_rate) as max from `tabItem Tax Template Detail` itd, `tabItem Tax Template` itt where itd.parent=itt.name AND itt.name IN {}'''.format(tuple(tax_tem)),as_dict=1)

        else:
            data = frappe.db.sql('''Select min(itd.tax_rate) as min, max(itd.tax_rate) as max from `tabItem Tax Template Detail` itd, `tabItem Tax Template` itt where itd.parent=itt.name AND itt.name = "{}" '''.format(tax_tem[0]),as_dict=1)

        for d in data:
            max_value = d.get('max')
            min_value = d.get('min')
        
        if doc_item.tax_rule == 'Maximum Tax':
            dynamic_tax = flt(flt(row.service_charges) * max_value) / 100
            
        else:
            dynamic_tax = flt(flt(row.service_charges) * (min_value*2)) / 100
        
        return dynamic_tax, Services_charge

    else:
        for tax_item in doc_item.taxes:
            temp = tax_item.item_tax_template

        data = frappe.db.sql('''Select min(itd.tax_rate) as min, max(itd.tax_rate) as max from `tabItem Tax Template Detail` itd, `tabItem Tax Template` itt where itd.parent=itt.name AND itt.name = "{}" '''.format(temp),as_dict=1)

        for d in data:
            max_value = d.get('max')
            # min_value = d.get('min')

        static_tax = flt(flt(row.service_charges) * max_value) / 100

        return static_tax, Services_charge

 
@frappe.whitelist()
def item_tax(item_row, tax_category):
    item_row = frappe.parse_json(item_row)
    tax_tamp = item_row.item_tax_template
    if tax_category != '':
        amount = item_row.amount
        data = frappe.db.sql('''Select min(itd.tax_rate) as min, max(itd.tax_rate) as max from `tabItem Tax Template Detail` itd, `tabItem Tax Template` itt where itd.parent=itt.name AND itt.name = "{}"'''.format(tax_tamp),as_dict=1)

        for i in data:
            if i.get('max') != None and i.get('min') != None:
                max_amt = amount * i.get('max') / 100
                min_amt = amount * i.get('min') / 100
                max_per = i.get('max')
                min_per = i.get('min')
                
                return {'max_per': max_per, 'min_per': min_per, 'max_amt': max_amt, 'min_amt': min_amt}

            else :
                frappe.msgprint("Please Add Item Tax in Item Doctype")
    else :
        frappe.msgprint("Please Fill Tax Category")