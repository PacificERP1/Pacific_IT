import frappe
from frappe.utils import flt

@frappe.whitelist()
def services_charges(row, item):
    row = frappe.parse_json(row)
    item = frappe.parse_json(item)

    doc_item = frappe.get_doc('Item', row.service_item)
    for i in doc_item.item_defaults:
        account_head = i.expense_account

    if doc_item.tax_type == 'Dynamic Tax':

        tax_tem = []
        for i in item:
            if i.get('item_tax_template'):
                tax_tem.append(i.get('item_tax_template'))


        if tax_tem and len(tax_tem) >1:
            data = frappe.db.sql('''Select min(itd.tax_rate) as min, max(itd.tax_rate) as max from `tabItem Tax Template Detail` itd, `tabItem Tax Template` itt where itd.parent=itt.name AND itt.name IN {}'''.format(tuple(tax_tem)),as_dict=1)

        elif tax_tem and  len(tax_tem) ==1:
            data = frappe.db.sql('''Select min(itd.tax_rate) as min, max(itd.tax_rate) as max from `tabItem Tax Template Detail` itd, `tabItem Tax Template` itt where itd.parent=itt.name AND itt.name = "{}" '''.format(tax_tem[0]),as_dict=1)
        
        else:
            data=[]
            frappe.msgprint("Please Select Tax Category And Select Your Item Tax Template In Item Table")

        if data:
            for d in data:
                max_value = d.get('max')
                min_value = d.get('min')
            
            if doc_item.tax_rule == 'Maximum Tax':
                dynamic_tax = flt(flt(row.service_charges) * max_value) / 100
                
            else:
                dynamic_tax = flt(flt(row.service_charges) * (min_value*2)) / 100
            
            return dynamic_tax, account_head

    elif doc_item.tax_type == 'Static Tax':
        for tax_item in doc_item.taxes:
            temp = tax_item.item_tax_template

        data = frappe.db.sql('''Select min(itd.tax_rate) as min, max(itd.tax_rate) as max from `tabItem Tax Template Detail` itd, `tabItem Tax Template` itt where itd.parent=itt.name AND itt.name = "{}" '''.format(temp),as_dict=1)

        for d in data:
            max_value = d.get('max')
            # min_value = d.get('min')

        static_tax = flt(flt(row.service_charges) * max_value) / 100

        return static_tax, account_head

    else:
        frappe.msgprint("Please Select Tax Type in item Doctype Tax Section")
 
@frappe.whitelist()
def item_tax(item_row, tax_category = None):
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


@frappe.whitelist()
def get_doc(doc):
    doc = frappe.parse_json(doc)
    item_tab = doc.get('items')
        
    if doc.get('tax_category'):
        
        data = frappe.db.sql(''' Select min(itd.tax_rate) as min, max(itd.tax_rate) as max, itt.name as item_tax_template 
                            from `tabItem Tax Template Detail` itd, 
                            `tabItem Tax Template` itt where itd.parent=itt.name AND itt.name in ({})
                            '''.format(",".join({ frappe.db.escape(item.get('item_tax_template')) for item in item_tab})),as_dict=1,debug=True)

        item_tax_values = {f"{item.item_tax_template}": {"min": item.min, "max": item.max} for item in data}

        
        item_wise_values = {}

        for value in item_tab:
            amount = flt(value.get('amount'))
            # data = frappe.db.sql('''Select min(itd.tax_rate) as min, max(itd.tax_rate) as max from `tabItem Tax Template Detail` itd, `tabItem Tax Template` itt where itd.parent=itt.name AND itt.name = "{}"'''.format(value.get('item_tax_template')),as_dict=1)

            if item_tax_values.get(value.get('item_tax_template')):
                item_tax = item_tax_values.get(value.get('item_tax_template'))
            
                if item_tax.get('max') != None and item_tax.get('min') != None:
                    max_amt = amount * item_tax.get('max') / 100
                    min_amt = amount * item_tax.get('min') / 100
                    max_per = item_tax.get('max')
                    min_per = item_tax.get('min')
                    
                    item_wise_values[f"{value.item_code}"] = {'max_per': max_per, 'min_per': min_per, 'max_amt': max_amt, 'min_amt': min_amt}

        return item_wise_values

