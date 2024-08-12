import frappe
from frappe import _, bold
from erpnext.manufacturing.doctype.job_card.job_card import  JobCard


from frappe.utils import (
	cint,
	flt,
	get_link_to_form,
	nowdate
	)
#create job card against serial no when you have submit orginal job card 
def create_job_card(self,event):
	
	if self.custom_stock_entry_serial_no:
		if "Yes" in list(map(lambda x: x.get("rework"),self.custom_stock_entry_serial_no)):
			self.process_loss_qty=0
			doc=frappe.new_doc("Job Card")
			doc.work_order=self.work_order
			doc.posting_date=self.posting_date
			doc.company=self.company
			doc.bom_no=self.bom_no
			doc.wip_warehouse=self.wip_warehouse
			doc.production_item=self.production_item
			doc.item_name=self.item_name
			doc.operation=self.operation
			doc.workstation=self.workstation
			doc.workstation_type=self.workstation_type
			doc.custom_batch_no=self.custom_batch_no
			doc.custom_slab_no_from=self.custom_slab_no_from
			doc.custom_color=self.custom_color
			doc.custom_slab_no_to=self.custom_slab_no_to
			doc.custom_thickness=self.custom_thickness
			doc.operation_id=self.operation_id
			doc.custom_length=self.custom_length
			doc.custom_width=self.custom_width
			doc.custom_weight=self.custom_weight
			for_qty=0
			for item in self.custom_stock_entry_serial_no:
				if item.rework=="Yes":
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
                    "rework":"No",
					"grade":item.grade,
					"weight":item.weight
                    })
			doc.for_quantity=flt(len(doc.custom_stock_entry_serial_no))	
			doc.save()
		for item in self.custom_stock_entry_serial_no:
			if item.rework in ["No","Scrap"]:
				frappe.db.set_value("Serial No",item.slab_no,{
												  "custom_length":item.get("length"),
												  "custom_width":item.get("width"),
												  "custom_weight":item.get("weight"),
												  "custom_grade":item.get("grade"),
												  "custom_remarks":item.get("remarks"),
												  "custom_defects":item.get("defects"),
												  "custom_thickness":item.get("thickness"),
												  "custom_color_code":item.get("color_code_name"),
												  "custom_is_scrap":1 if item.get("rework")=="Scrap" else 0,})

           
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
		if data and len(data) > 0:
			for_quantity = flt(data[0].completed_qty)
			time_in_mins = flt(data[0].time_in_mins)
			process_loss_qty = 0
		wo = frappe.get_doc("Work Order", self.work_order)
		if self.is_corrective_job_card:
			JobCard.update_corrective_in_work_order(wo)

		elif self.operation_id:
			JobCard.validate_produced_quantity(self=self,for_quantity=flt(data[0].completed_qty), process_loss_qty=0, wo=frappe.get_doc("Work Order", self.work_order))
			JobCard.update_work_order_data(self=self,for_quantity=flt(data[0].completed_qty), process_loss_qty=0, time_in_mins=flt(data[0].time_in_mins), wo=frappe.get_doc("Work Order", self.work_order))


def custom_create_job_card(work_order, row, enable_capacity_planning=False, auto_create=False):
	production_plan=frappe.db.get_value("Work Order",work_order,"production_plan")
	work_order_data=''
	if production_plan:
		work_order_data=frappe.db.sql("""SELECT 
							wo.name AS work_order,
							jc.name AS job_card,
							jc.custom_batch_no AS custom_batch_no,
							jc.custom_color as custom_color,
							jc.custom_slab_no_from as custom_slab_no_from,
							jc.custom_slab_no_to as custom_slab_no_to,
							jc.custom_thickness as custom_thickness,
							jc.custom_length as custom_length,
							jc.custom_width as custom_width,
							jc.custom_weight as custom_weight   		 
						FROM 
							`tabWork Order` wo
						JOIN 
							`tabJob Card` jc ON jc.work_order = wo.name 
						WHERE 
							wo.status = 'Completed' 
							AND wo.production_plan_sub_assembly_item IS NOT NULL 
							AND wo.production_plan = '{production_plan}' 
							AND jc.status='Completed' 	
						ORDER BY 
							wo.creation DESC 
						LIMIT 1;
						""".format(production_plan=production_plan),as_dict=1)
	doc = frappe.new_doc("Job Card")
	doc.update(
		{
			"work_order": work_order.name,
			"workstation_type": row.get("workstation_type"),
			"operation": row.get("operation"),
			"workstation": row.get("workstation"),
			"posting_date": nowdate(),
			"for_quantity": row.job_card_qty or work_order.get("qty", 0),
			"operation_id": row.get("name"),
			"custom_batch_no":work_order_data[0].custom_batch_no if work_order_data else '',
			"custom_color":work_order_data[0].custom_color if work_order_data else '',
			"custom_slab_no_from":work_order_data[0].custom_slab_no_from if work_order_data else '',
			"custom_slab_no_to":work_order_data[0].custom_slab_no_to if work_order_data else '',
			"custom_thickness":work_order_data[0].custom_thickness if work_order_data else '',
			"custom_length":work_order_data[0].custom_length if work_order_data else '',
			"custom_width":work_order_data[0].custom_width if work_order_data else '',
			"custom_weight":work_order_data[0].custom_weight if work_order_data else '',
			"bom_no": work_order.bom_no,
			"project": work_order.project,
			"company": work_order.company,
			"sequence_id": row.get("sequence_id"),
			"wip_warehouse": work_order.wip_warehouse,
			"hour_rate": row.get("hour_rate"),
			"serial_no": row.get("serial_no"),
		}
	)

	if work_order.transfer_material_against == "Job Card" and not work_order.skip_transfer:
		doc.get_required_items()

	if auto_create:
		doc.flags.ignore_mandatory = True
		if enable_capacity_planning:
			doc.schedule_time_logs(row)

		doc.insert()
		frappe.msgprint(
			_("Job card {0} created").format(get_link_to_form("Job Card", doc.name)), alert=True
		)

	if enable_capacity_planning:
		# automatically added scheduling rows shouldn't change status to WIP
		doc.db_set("status", "Open")

	return doc


def validate(self, event = None):
	if self.custom_stock_entry_serial_no:
		for slab_no_data in self.custom_stock_entry_serial_no:
			if slab_no_data.get("grade") == "Rework" and frappe.db.get_value("Operation",self.operation,"custom_is_rework"):
				slab_no_data.rework = "Yes"