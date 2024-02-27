import frappe
from erpnext.manufacturing.doctype.job_card.job_card import  JobCard


from frappe.utils import (
	
	cint,
	flt,
)
#create job card against serial no when you have submit orginal job card 
def create_job_card(self,event):
    self.process_loss_qty=0
    for item in self.custom_stock_entry_serial_no:
        if item.rework=="Yes":
            doc=frappe.new_doc("Job Card")
            doc.work_order=self.work_order
            doc.posting_date=self.posting_date
            doc.company=self.company
            doc.bom_no=self.bom_no
            doc.wip_warehouse=self.wip_warehouse
            doc.production_item=self.production_item
            doc.item_name=self.item_name
            doc.for_quantity=self.for_quantity
            doc.operation=self.operation
            doc.workstation=self.workstation
            doc.workstation_type=self.workstation_type
            doc.custom_batch_no=self.custom_batch_no
            doc.custom_slab_no_from=self.custom_slab_no_from
            doc.custom_color=self.custom_color
            doc.custom_slab_no_to=self.custom_slab_no_to
            doc.custom_thickness=self.custom_thickness
            doc.operation_id=self.operation_id
            doc.append("custom_stock_entry_serial_no",  {
                "slab_no":item.slab_no,
                "batch_no":item.batch_no,
                "color_code_name":item.color_code_name,
                "item_code":item.item_code,
                "thickness":item.thickness,
                "defects":item.defects,
                "remarks":item.remarks,
                "qty":item.qty,
                "length":item.length,
                "width":item.width,
                "rework":"No"
            })
            doc.save()
           
#override update work order for process loss qty set be 0
def custom_update_work_order(self):
    
		if not self.work_order:
			
			return

		if self.is_corrective_job_card and not cint(
			frappe.db.get_single_value(
				"Manufacturing Settings", "add_corrective_operation_cost_in_finished_good_valuation"
			)
		):
			return

		for_quantity, time_in_mins, process_loss_qty = 0, 0, 0
		from_time_list, to_time_list = [], []

		field = "operation_id"
		data = self.get_current_operation_data()
		print(data,">>>>>>>;;")
		if data and len(data) > 0:
			print(flt(data[0].completed_qty),">>>>>>>>>>>>")
			for_quantity = flt(data[0].completed_qty)
			time_in_mins = flt(data[0].time_in_mins)
			process_loss_qty = 0

		wo = frappe.get_doc("Work Order", self.work_order)
		if self.is_corrective_job_card:
			JobCard.update_corrective_in_work_order(wo)

		elif self.operation_id:
			JobCard.validate_produced_quantity(self=self,for_quantity=flt(data[0].completed_qty), process_loss_qty=0, wo=frappe.get_doc("Work Order", self.work_order))
			JobCard.update_work_order_data(self=self,for_quantity=flt(data[0].completed_qty), process_loss_qty=0, time_in_mins=flt(data[0].time_in_mins), wo=frappe.get_doc("Work Order", self.work_order))
 
   
    
   