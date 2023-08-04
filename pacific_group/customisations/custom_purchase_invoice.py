import frappe
from frappe.utils import flt

@frappe.whitelist()
def services_charges(row, item):
    row = frappe.parse_json(row)
    item = frappe.parse_json(item)
    sum=0  
    for service_item in row:
        doc_item = frappe.get_doc('Item', service_item["service_item"])
        account_head = service_item.get("account_head")
        tax_tem = []
        condition=""
        sql_query = '''Select min(itd.tax_rate) as min, max(itd.tax_rate) as max from `tabItem Tax Template Detail` itd, `tabItem Tax Template` itt where itd.parent=itt.name AND itt.name IN {} '''    
        if doc_item.tax_type == 'Dynamic Tax':
            condition=True
            for temp in item:
                if temp.get('item_tax_template'):
                    tax_tem.append(temp.get('item_tax_template'))
                else:
                    frappe.msgprint("Please Select Tax Category And Select Your Item Tax Template In Item Table")    
        elif doc_item.tax_type == 'Static Tax':
            condition=False
            for tax_item in doc_item.taxes:
                if tax_item.item_tax_template:
                    tax_tem.append(tax_item.item_tax_template)
                else:
                    frappe.msgprint("Please Select Tax Category And Select Your Item Tax Template In Item Table")                
        if tax_tem:        
            if len(tax_tem)==1:
                tax_tem=str(tuple(tax_tem))[:-2]+")"
            else:
                tax_tem=tuple(tax_tem)
            data = frappe.db.sql(sql_query.format(tax_tem),as_dict=1)

            for price in data:
                max_value = price.get('max')
                min_value = price.get('min')
                if condition:
                    if doc_item.tax_rule == 'Maximum Tax':
                        sum = sum + (flt(service_item.get("service_charges")) * max_value) / 100
                    else:
                        sum = sum + (flt(service_item.get("service_charges")) * (min_value*2)) / 100
                else:
                    sum = sum + (flt(service_item.get("service_charges")) * max_value) / 100
        else:
            frappe.msgprint("Please Select Tax Type in item Doctype Tax Section")
    return sum, account_head       
 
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
    import json
    doc = json.loads(doc)
    
    item_tab = doc.get('items')
    if doc.get('tax_category'):

        data = frappe.db.sql(''' Select min(itd.tax_rate) as min, max(itd.tax_rate) as max, itt.name as item_tax_template 
                            from `tabItem Tax Template Detail` itd, 
                            `tabItem Tax Template` itt where itd.parent=itt.name AND itt.name in ({})
                             group by itd.parent, itt.name
                            '''.format(",".join({ f"'{item.get('item_tax_template')}'" for item in item_tab })),as_dict=1)
        
        item_tax_values = {f"{item.item_tax_template}": {"min": item.min, "max": item.max} for item in data}

        item_wise_values = {}

        for value in item_tab:
            amount = flt(value.get('amount'))

            if item_tax_values.get(value.get('item_tax_template')):
                item_tax = item_tax_values.get(value.get('item_tax_template'))
            
                if item_tax.get('max') != None and item_tax.get('min') != None:
                    max_amt = amount * item_tax.get('max') / 100
                    min_amt = amount * item_tax.get('min') / 100
                    max_per = item_tax.get('max')
                    min_per = item_tax.get('min')
                    
                    item_wise_values[f"{value.get('item_code')}"] = {'max_per': max_per, 'min_per': min_per, 'max_amt': max_amt, 'min_amt': min_amt}

        return item_wise_values



@frappe.whitelist()
def get_account_head(row,company):
    row = frappe.parse_json(row)
    account_head=frappe.db.get_value('Item Default', {'parent': row.service_item,'company':company}, ['expense_account'])
    if account_head:
        return account_head
    else:
        frappe.msgprint('Please add expense_account in item default')     