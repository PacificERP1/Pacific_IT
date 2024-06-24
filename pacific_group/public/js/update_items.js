frappe.provide("erpnext.utils");

erpnext.utils.update_child_items = function(opts) {
	const frm = opts.frm;
	const cannot_add_row = (typeof opts.cannot_add_row === 'undefined') ? true : opts.cannot_add_row;
	const child_docname = (typeof opts.cannot_add_row === 'undefined') ? "items" : opts.child_docname;
	const child_meta = frappe.get_meta(`${frm.doc.doctype} Item`);
	const get_precision = (fieldname) => child_meta.fields.find(f => f.fieldname == fieldname).precision;
	let item_data={}
	this.data = frm.doc[opts.child_docname].map((d) => {
		item_data={
			"docname": d.name,
			"name": d.name,
			"item_code": d.item_code,
			"delivery_date": d.delivery_date,
			"schedule_date": d.schedule_date,
			"conversion_factor": d.conversion_factor,
			"qty": d.qty,
			"rate": d.rate,
			"uom": d.uom
		}
		if(cur_frm.doc.doctype==="Sales Order"){
			item_data["uom_factor"]=d.uom_factor
			item_data["quantity"]=d.quantity
			item_data["area_rate"]=d.area_rate
		}
		return item_data
	});

	const fields = [{
		fieldtype:'Data',
		fieldname:"docname",
		read_only: 1,
		hidden: 1,
	}, {
		fieldtype:'Link',
		fieldname:"item_code",
		options: 'Item',
		in_list_view: 1,
		read_only: 0,
		disabled: 0,
		label: __('Item Code'),
		get_query: function() {
			let filters;
			if (frm.doc.doctype == 'Sales Order') {
				filters = {"is_sales_item": 1};
			} else if (frm.doc.doctype == 'Purchase Order') {
				if (frm.doc.is_subcontracted) {
					if (frm.doc.is_old_subcontracting_flow) {
						filters = {"is_sub_contracted_item": 1};
					} else {
						filters = {"is_stock_item": 0};
					}
				} else {
					filters = {"is_purchase_item": 1};
				}
			}
			return {
				query: "erpnext.controllers.queries.item_query",
				filters: filters
			};
		}
	}, {
		fieldtype:'Link',
		fieldname:'uom',
		options: 'UOM',
		read_only: 0,
		label: __('UOM'),
		reqd: 1,
		onchange: function () {
			frappe.call({
				method: "erpnext.stock.get_item_details.get_conversion_factor",
				args: { item_code: this.doc.item_code, uom: this.value },
				callback: r => {
					if(!r.exc) {
						if (this.doc.conversion_factor == r.message.conversion_factor) return;

						const docname = this.doc.docname;
						cur_dialog.fields_dict.trans_items.df.data.some(doc => {
							if (doc.docname == docname) {
								doc.conversion_factor = r.message.conversion_factor;
								cur_dialog.fields_dict.trans_items.grid.refresh();
								return true;
							}
						})
					}
				}
			});
		}
	},
	{
		fieldtype:'Float',
		fieldname:"qty",
		default: 0,
		read_only: 0,
		in_list_view: 1,
		label: __('Qty'),
		precision: get_precision("qty")
	},
	{
		fieldtype:'Currency',
		fieldname:"rate",
		options: "currency",
		default: 0,
		read_only: 0,
		in_list_view: 1,
		label: __('Rate'),
		precision: get_precision("rate"),
		onchange :function(){
			if (frm.doc.doctype != 'Sales Order') return;
			frappe.call({
				method: "erpnext.stock.get_item_details.get_conversion_factor",
				args: { item_code: this.doc.item_code, uom: this.doc.uom_factor },
				callback: r => {
					if(!r.exc) {
						if (this.doc.quantity == r.message.conversion_factor) return;
						const docname = this.doc.docname;
						cur_dialog.fields_dict.trans_items.df.data.some(doc => {
							if (doc.docname == docname) {
								doc.quantity=doc.qty * r.message.conversion_factor
								doc.area_rate = doc.rate/r.message.conversion_factor;
								cur_dialog.fields_dict.trans_items.grid.refresh();
								return true;
							}
						})
					}
					else{
					frappe.throw("Please check the UOM Factor in item")
				}
			}
		});
		}
	}
];
	if (frm.doc.doctype == 'Sales Order'){
		let uom_factor={
			fieldtype:'Link',
			fieldname:'uom_factor',
			options: 'UOM',
			read_only: 0,
			label: __('UOM Factor'),
			reqd: 0,
			onchange: function () {
				frappe.call({
					method: "erpnext.stock.get_item_details.get_conversion_factor",
					args: { item_code: this.doc.item_code, uom: this.value },
					callback: r => {
						if(!r.exc) {
							if (this.doc.quantity == r.message.conversion_factor) return;
	
							const docname = this.doc.docname;
							cur_dialog.fields_dict.trans_items.df.data.some(doc => {
								if (doc.docname == docname) {
									doc.quantity = doc.qty * r.message.conversion_factor;
									doc.rate = doc.area_rate *  r.message.conversion_factor;
									doc.area_rate = doc.rate/r.message.conversion_factor;
									cur_dialog.fields_dict.trans_items.grid.refresh();
									return true;
								}
							})
						}
						else{
							frappe.throw("Please check the UOM Factor in item")
						}
					}
				});
			}
		}
		fields.push(uom_factor)
		let qty_sqmt={
			fieldtype:'Currency',
			fieldname:"area_rate",
			options: "rate_in_usd",
			default: 0,
			read_only: 0,
			in_list_view: 0,
			label: __('Rate per (SQFT/SQM)'),
			precision: get_precision("area_rate"),
			onchange: function () {
				frappe.call({
					method: "erpnext.stock.get_item_details.get_conversion_factor",
					args: { item_code: this.doc.item_code, uom: this.doc.uom_factor },
					callback: r => {
						if(!r.exc) {
							if (this.doc.quantity == r.message.conversion_factor) return;
							const docname = this.doc.docname;
							cur_dialog.fields_dict.trans_items.df.data.some(doc => {
								if (doc.docname == docname) {
									doc.quantity = doc.qty * r.message.conversion_factor;
									doc.rate = doc.area_rate * r.message.conversion_factor;
									cur_dialog.fields_dict.trans_items.grid.refresh();
									return true;
								}
							})
						}
						else{
							frappe.throw("Please check the UOM Factor in item")
						}
					}
				});	
			}
		}
		fields.push(qty_sqmt)
		}

	if (frm.doc.doctype == 'Sales Order' || frm.doc.doctype == 'Purchase Order' ) {
		fields.splice(2, 0, {
			fieldtype: 'Date',
			fieldname: frm.doc.doctype == 'Sales Order' ? "delivery_date" : "schedule_date",
			in_list_view: 1,
			label: frm.doc.doctype == 'Sales Order' ? __("Delivery Date") : __("Reqd by date"),
			reqd: 1
		})
		fields.splice(3, 0, {
			fieldtype: 'Float',
			fieldname: "conversion_factor",
			label: __("Conversion Factor"),
			precision: get_precision('conversion_factor')
		})
		if(frm.doc.doctype == 'Sales Order' ){
		fields.splice(6, 0, {
			fieldtype: 'Float',
			fieldname: "quantity",
			label: __("QTY per (SQFT/SQM)")
		})
	}
	}

	new frappe.ui.Dialog({
		title: __("Update Items"),
		size: "extra-large",
		fields: [
			{
				fieldname: "trans_items",
				fieldtype: "Table",
				label: "Items",
				cannot_add_rows: cannot_add_row,
				in_place_edit: false,
				reqd: 1,
				data: this.data,
				get_data: () => {
					return this.data;
				},
				fields: fields
			},
		],
		primary_action: function() {
			const trans_items = this.get_values()["trans_items"].filter((item) => !!item.item_code);
			frappe.call({
				method: 'erpnext.controllers.accounts_controller.update_child_qty_rate',
				freeze: true,
				args: {
					'parent_doctype': frm.doc.doctype,
					'trans_items': trans_items,
					'parent_doctype_name': frm.doc.name,
					'child_docname': child_docname
				},
				callback: function() {
					frm.reload_doc();
				}
			});
			this.hide();
			refresh_field("items");
		},
		primary_action_label: __('Update')
	}).show();
}