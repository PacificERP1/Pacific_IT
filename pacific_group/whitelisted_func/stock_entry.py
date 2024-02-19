
from frappe.utils import (
	cint,
	comma_or,
	cstr,
	flt,
	format_time,
	formatdate,
	getdate,
	month_diff,
	nowdate,
)

# import frappe

# @frappe.whitelist(allow_guest=True)
# def get_work_order(work_order):
#     custom_item_details = frappe.get_all('Stock Entry Serial No',
#         filters={
#             'parent': work_order,
#             "rework": "No"
#             },
#         fields=['slab_no', 'batch_no', 'color_code_name', 'item_code', 'thickness', 'defects', 'remarks','qty']
#     )
#     return {'custom_item_details': custom_item_details}


import frappe

@frappe.whitelist()
def get_serial_numbers(from_, to,item_code,qty):
    """
    Fetch serial numbers within the specified range.
    """
    
    s_no = frappe.db.sql(""" select name,batch_no,item_code from `tabSerial No` where status="Inactive" and item_code = '{2}' and name between {0} and {1} LIMIT {3}

 """.format(from_,to,item_code,qty),as_dict=1)
    

    return s_no


@frappe.whitelist()
def make_stock_entry(work_order_id, purpose, qty=None):

    work_order = frappe.get_doc("Work Order", work_order_id)

    if not frappe.db.get_value("Warehouse", work_order.wip_warehouse, "is_group"):
        wip_warehouse = work_order.wip_warehouse
    else:
        wip_warehouse = None

    stock_entry = frappe.new_doc("Stock Entry")
    stock_entry.purpose = purpose
    stock_entry.work_order = work_order_id
    stock_entry.company = work_order.company
    stock_entry.from_bom = 1
    stock_entry.bom_no = work_order.bom_no
    stock_entry.use_multi_level_bom = work_order.use_multi_level_bom

    stock_entry.fg_completed_qty = (
        qty if qty is not None else (flt(work_order.qty) - flt(work_order.produced_qty))
    )


    if work_order.bom_no:
        stock_entry.inspection_required = frappe.db.get_value(
            "BOM", work_order.bom_no, "inspection_required"
        )
        

    if purpose == "Material Transfer for Manufacture":
        stock_entry.to_warehouse = wip_warehouse
        stock_entry.project = work_order.project
    else:
        stock_entry.from_warehouse = wip_warehouse
        stock_entry.to_warehouse = work_order.fg_warehouse
        stock_entry.project = work_order.project

    stock_entry.set_stock_entry_type()
    stock_entry.get_items()
    custom_item_details_no = get_items_work_order(stock_entry, work_order_id)
    append_items_to_stock_entry(stock_entry, custom_item_details_no)

    stock_entry.set_serial_no_batch_for_finished_good()

    return stock_entry.as_dict()




def append_items_to_stock_entry(stock_entry, custom_item_details_no):
    items = stock_entry.get("items", [])

    for custom_item_detail in custom_item_details_no.get("custom_item_details_no", []):
        item_batch = frappe.new_doc("Stock Entry Detail")
        set_common_item_properties(item_batch, stock_entry, custom_item_detail)
        items.append(item_batch)

    stock_entry.set("items", items)




def set_common_item_properties(item, stock_entry, item_detail):  
    item.item_code = item_detail.get("item_code")
    item.serial_no = item_detail.get("slab_no")
    item.batch_no = item_detail.get("batch_no")
    item.qty = item_detail.get("qty")
    item.custom_rework = item_detail.get('rework')
    item.custom_color_code__name = item_detail.get("color_code_name")
    item.custom_tickness = item_detail.get("thickness")
    item.custom_defects = item_detail.get("defects")
    item.remarks = item_detail.get("custom_remarks")
    item.basic_rate = item_detail.get("valuation_rate")
    item.allow_zero_valuation_rate = 1
    item.is_finished_item = item_detail.get("is_finished_item", 0)

    if stock_entry.purpose == "Manufacture":
        item.t_warehouse = stock_entry.to_warehouse
    else:
        item.t_warehouse = stock_entry.to_warehouse





# def get_items_work_order(stock_entry, work_order_id):
#     work_order = frappe.get_doc("Work Order", work_order_id)

#     custom_item_details = frappe.get_all('Stock Entry Serial No',
#                                          filters={
#                                                   'parent': work_order_id,
#                                                   'rework': 'No'},
#                                          fields=['slab_no', 'batch_no', 'item_code', 'qty', 'color_code_name', 'thickness', 'defects', 'remarks','rework']
#                                          )
    

#     item_details = frappe.get_all('Work Order Item',
#                                   filters={'parent': work_order_id},
#                                   fields=['item_code', 'source_warehouse']
#                                   )
 

#     return {'custom_item_details': custom_item_details, 'item_details': item_details}


# def get_items_work_order(stock_entry, work_order_id):
#     work_order = frappe.get_doc("Work Order", work_order_id)

#     sql_query = """
#         SELECT slab_no, batch_no, item_code, qty, color_code_name, thickness, defects, remarks, rework
#         FROM `tabStock Entry Serial No`
#         WHERE parent = %s AND (rework = 'Yes' OR rework = 'No')
#     """

#     custom_item_details = frappe.db.sql(sql_query, (work_order_id,), as_dict=True)

#     item_details = frappe.get_all('Work Order Item',
#                                   filters={'parent': work_order_id},
#                                   fields=['item_code', 'source_warehouse']
#                                   )

#     custom_item_details_yes = [item for item in custom_item_details if item['rework'] == 'Yes']
#     custom_item_details_no = [item for item in custom_item_details if item['rework'] == 'No']
#     return {
#         'custom_item_details_yes': custom_item_details_yes,
#         'custom_item_details_no': custom_item_details_no,
#         'item_details': item_details
#     }




import frappe

def get_items_work_order(stock_entry, work_order_id):
    
    work_order = frappe.get_doc("Work Order", work_order_id)

    sql_query = """
        SELECT slab_no, batch_no, item_code, qty, color_code_name, thickness, defects, remarks, rework
        FROM `tabStock Entry Serial No`
        WHERE parent = %s AND (rework = 'Yes' OR rework = 'No')
    """

    custom_item_details = frappe.db.sql(sql_query, (work_order_id,), as_dict=True)

    item_details = frappe.get_all('Work Order Item',
                                  filters={'parent': work_order_id},
                                  fields=['item_code', 'source_warehouse']
                                  )
    custom_item_details_yes = [item for item in custom_item_details if item['rework'] == 'Yes']
    custom_item_details_no = [item for item in custom_item_details if item['rework'] == 'No']

    if custom_item_details_yes:
        new_stock_entry = frappe.new_doc("Stock Entry")
        new_stock_entry.work_order = work_order_id
        new_stock_entry.stock_entry_type = "Material Transfer"
        new_stock_entry.purpose = "Material Transfer"
        new_stock_entry.from_warehouse = work_order.source_warehouse
        new_stock_entry.to_warehouse = work_order.source_warehouse 
        new_stock_entry.set("items", [{
            'item_code': item['item_code'],
            'qty': "1",
            'uom': "Nos",
            's_warehouse':  work_order.source_warehouse,
            't_warehouse':work_order.source_warehouse  ,
            'serial_no': item['slab_no'],
            'batch_no': item['batch_no']
        } for item in custom_item_details_yes])

        new_stock_entry.save()


    return {
        'custom_item_details_yes': custom_item_details_yes,
        'custom_item_details_no': custom_item_details_no,
        'item_details': item_details
    }



def add_finished_goods(self, args, item):
		return
		




def validate (doc,method):
     pass




def stock_entry_validation(doc, method):
     pass


from  erpnext.stock.doctype.stock_entry.stock_entry import get_default_cost_center



def add_to_stock_entry_detail(self, item_dict, bom_no=None):
    for d, item_row in item_dict.items():
        
        if isinstance(item_row, dict):
            quantity = item_row.get('qty', 0)
            item_code = item_row.get("item_code")
            rework  = item_row.get("custom_rework")

            
            serial_numbers = frappe.db.get_list(
                "Serial No",
                filters={"item_code": item_code},
                fields=["name", "batch_no", "serial_no"]
            )

            for _ in range(int(quantity)):
                stock_uom = item_row.get("stock_uom") or frappe.db.get_value("Item", d, "stock_uom")

                se_child = self.append("items")
                se_child.s_warehouse = item_row.get("from_warehouse")
                se_child.t_warehouse = item_row.get("to_warehouse")
                se_child.allow_zero_valuation_rate = 1
                se_child.item_code = item_code
                se_child.uom = item_row["uom"] if item_row.get("uom") else stock_uom
                se_child.stock_uom = stock_uom
                se_child.qty = "1"

                if serial_numbers and _ < len(serial_numbers):
                    serial_number = serial_numbers[_]
                    se_child.batch_no = serial_number.get("batch_no")
                    se_child.serial_no = serial_number.get("serial_no")

                else:
                    se_child.batch_no = None
                    se_child.serial_no = None


                se_child.allow_alternative_item = item_row.get("allow_alternative_item", 0)
                se_child.subcontracted_item = item_row.get("main_item_code")
                se_child.cost_center = item_row.get("cost_center") or get_default_cost_center(
                    item_row, company=self.company
                )
                se_child.is_finished_item = item_row.get("is_finished_item", 0)
                se_child.is_scrap_item = item_row.get("is_scrap_item", 0)
                se_child.po_detail = item_row.get("po_detail")
                se_child.sco_rm_detail = item_row.get("sco_rm_detail")

                for field in [
                    self.subcontract_data.rm_detail_field,
                    "original_item",
                    "expense_account",
                    "description",
                    "item_name",
                    "serial_no",
                    "batch_no",
                    "allow_zero_valuation_rate",
                ]:
                    if item_row.get(field):
                        se_child.set(field, item_row.get(field))

                if se_child.s_warehouse is None:
                    se_child.s_warehouse = self.from_warehouse
                if se_child.t_warehouse is None:
                    se_child.t_warehouse = self.to_warehouse
                se_child.conversion_factor = flt(item_row.get("conversion_factor")) or 1
                se_child.transfer_qty = flt(
                                item_row["qty"] * se_child.conversion_factor, se_child.precision("qty")
                            )
                se_child.bom_no = bom_no
                se_child.job_card_item = item_row.get("job_card_item") if self.get("job_card") else None










from frappe import _
import frappe

@frappe.whitelist()
def create_batch_entry(item, batch_no, custom_prefix=None):
    try:
        batch_id = f"{custom_prefix or ''}{batch_no}"
        batch_doc = frappe.new_doc('Batch')
        batch_doc.item = item
        batch_doc.batch_id = batch_id
        batch_doc.insert()

        return batch_doc.batch_id
    except Exception as e:

        return None





@frappe.whitelist()
def create_serial_number_entries(from_number, qty, batch_no,item_code,thickness=None,color=None, custom_prefix=None):
    from_alpha, from_digit = ''.join(filter(str.isalpha, from_number)), int(''.join(filter(str.isdigit, from_number)))

    qty = int(qty)
    serial_numbers = []

    for i in range(1, qty + 1):
        serial_no = f"{custom_prefix or ''}{from_alpha}{from_digit + i - 1}"


        existing_serial = frappe.get_all('Serial No', filters={'serial_no': serial_no})
        if existing_serial:
            frappe.msgprint(f"Serial No {serial_no} already exists.")
        else:
            doc = frappe.get_doc({
                'doctype': 'Serial No',
                'serial_no': serial_no,
                'batch_no': custom_prefix+batch_no if custom_prefix else batch_no,
                'item_code': item_code,
                'custom_thickness' : thickness,
                'custom_prefix': custom_prefix ,
                'custom_color_code' : color
                
            })

            doc.insert()
            serial_numbers.append(str(doc.name))

    return serial_numbers










def update_serial_no(doc, method):

    for entry_detail in doc.get("items"):
        serial_number = entry_detail.get("serial_no")
        color = entry_detail.get("custom_color_code__name")
        thickness = entry_detail.get("custom_tickness")

        sql_query = f"""
            UPDATE `tabSerial No`
            SET custom_color_code = '{color}', custom_thickness = '{thickness}'
            WHERE serial_no = '{serial_number}'
        """

        frappe.db.sql(sql_query)









@frappe.whitelist()
def get_pro_plan(work_order,production_plan):
    print(work_order)
    production_plan = frappe.get_value('Work Order', {'name': work_order}, ['name', 'production_plan', 'production_plan_sub_assembly_item'], as_dict=True)
    print("\n\n\n\n\n\n\n\n\n\n\n\n",production_plan)

    return production_plan
