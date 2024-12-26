
frappe.ui.form.on('Job Card', {
    refresh:function(frm){
        frm.fields_dict['custom_stock_entry_serial_no'].grid.cannot_add_rows=true
        $('.btn.btn-xs.btn-danger.grid-remove-rows').hide()
        frm.set_df_property('operation_row_number', 'reqd', 0);
        frappe.db.get_value("Operation",frm.doc.operation,"custom_is_rework").then(get_remark_value=>{
            if (! get_remark_value.message.custom_is_rework){
                frm.fields_dict.custom_stock_entry_serial_no.grid.update_docfield_property('rework', 'hidden', 1);
                update_grid_stock_entry_serial_no(frm,get_remark_value.message.custom_is_rework)
                refresh_field("custom_stock_entry_serial_no")
            }
            else{
                reset_grid_stock_entry_serial_no(frm)
            }
        })
    },
    validate: function(frm){
        if (frm.doc.custom_stock_entry_serial_no){
            // frm.set_value("time_logs",[])
            // frm.set_value("scrap_items",[])
            let completed_qty=frm.doc.custom_stock_entry_serial_no.filter(item => item.rework === "No")
            let row = frm.add_child("time_logs");
            row.completed_qty=completed_qty.length
            let scraped_items=frm.doc.custom_stock_entry_serial_no.filter(item => item.rework === "Scrap")
            if (scraped_items.length>0){
            let scrap_row = frm.add_child("scrap_items");
            scrap_row.item_code=frm.doc.production_item
            scrap_row.stock_qty=scraped_items.length
            }
        }
    },

   
    custom_get_slab_no: function(frm) {

        var from_number = frm.doc.custom_slab_no_from;
        var to_number = frm.doc.custom_slab_no_to;
        var batch_no = frm.doc.custom_batch_no;
        var color = frm.doc.custom_color;
        var thickness = frm.doc.custom_thickness;
        var item_code = frm.doc.production_item;
        var qty = frm.doc.for_quantity;
        var work_order = frm.doc.work_order;
        let length=frm.doc.custom_length
        let width=frm.doc.custom_width
        let weight=frm.doc.custom_weight
        // var pro_plan = frm.doc.production_plan;
        
        if (!batch_no) {
            frappe.msgprint(__('Please Select A batch No.'));
            return;
        }

        frappe.call({
            method: 'pacific_group.whitelisted_func.stock_entry.get_pro_plan',
            args: {
                work_order: work_order
            },
            callback: function (response) {
             
                if (response.message) {
                    var production_plan = response.message.production_plan;

                    frappe.db.get_doc('Production Plan', production_plan)
                    .then(r => {
                     

                        if (response.message &&  r.po_items) {   

                            var itemExists = false;
                            $.each(r.po_items, function(i, po_item) {
                                if (po_item.item_code === item_code) {
                                    itemExists = true;
                                    return false;
                                }
                            });

                          
                            frappe.call({
                                method: 'pacific_group.whitelisted_func.stock_entry.create_batch_entry',
                                args: {
                                    item: item_code,
                                    batch_no : batch_no,
                                    custom_prefix: itemExists ? "F-" : "M-",
        
                                },

                                 
                                callback: function(batchResponse) {
                                    if (batchResponse.message) {
                                       
                                        frappe.call({
                                            method: 'pacific_group.whitelisted_func.stock_entry.create_serial_number_entries',
                                            args: {
                                                from_number: from_number,
                                                to_number: to_number,
                                                batch_no: batch_no,
                                                color: color,
                                                qty: qty,
                                                thickness: thickness,
                                                item_code: item_code,
                                                custom_prefix: itemExists ? "F-" : "M-",
                                            },
                                            callback: function(serialResponse) {
                                               
                                                if (serialResponse.message) {
                                                    frm.clear_table('custom_stock_entry_serial_no');
                                                    
                                                    $.each(serialResponse.message, function(i, serial_number) {
                                                        var row = frm.add_child( 'custom_stock_entry_serial_no');
                                                        row.slab_no = serial_number;
                                                        row.batch_no = batch_no;
                                                        row.thickness = thickness;
                                                        row.color_code_name = color;
                                                        row.item_code = item_code;
                                                        row.qty = "1";
                                                        row.length=length
                                                        row.width=width
                                                        row.weight=weight
                                                       
                                                    });
        

                                                    frm.refresh_field('custom_stock_entry_serial_no');
                                                    frm.save()
                                                }
                                            }
                                        });
                                    }
                                }
                            });


                        


                        
                    }}
                    )


               
                

                    
                }
            }})
        }})

function update_grid_stock_entry_serial_no(frm) {
    let custom_stock_entry_serial_no = {
        "Stock Entry Serial No": [
            {
                "fieldname": "slab_no",
                "columns": 1
            },
            {
                "fieldname": "batch_no",
                "columns": 1
            },
            {
                "fieldname": "color_code_name",
                "columns": 1
            },
            {
                "fieldname": "thickness",
                "columns": 1
            },
            {
                "fieldname": "defects",
                "columns": 1
            },
            {
                "fieldname": "remarks",
                "columns": 1
            },
            {
                "fieldname": "length",
                "columns": 1
            },
            {
                "fieldname": "width",
                "columns": 1
            },
            {
                "fieldname": "weight",
                "columns": 1
            },
            {
                "fieldname": "grade",
                "columns": 1
            }
        ]
    };
    frappe.model.user_settings.save(frm.doctype, "GridView", custom_stock_entry_serial_no).then((r) => {
        frappe.model.user_settings[frm.doctype] = r.message || r;
        frappe.after_ajax(() => {
            frm.fields_dict.custom_stock_entry_serial_no.grid.reset_grid();
            frm.fields_dict.custom_stock_entry_serial_no.grid.refresh();
            // frm.fields_dict.stock_entry_detail.grid.reset_grid();
        });
        frm.refresh_fields("custom_stock_entry_serial_no")
    });
}

function reset_grid_stock_entry_serial_no(frm){
    let custom_stock_entry_serial_no = {
        "Stock Entry Serial No": [
            {
                "fieldname": "slab_no",
                "columns": 1
            },
            {
                "fieldname": "color_code_name",
                "columns": 1
            },
            {
                "fieldname": "thickness",
                "columns": 1
            },
            {
                "fieldname": "rework",
                "columns": 1
            },
            {
                "fieldname": "defects",
                "columns": 1
            },
            {
                "fieldname": "remarks",
                "columns": 1
            },
            {
                "fieldname": "length",
                "columns": 1
            },
            {
                "fieldname": "width",
                "columns": 1
            },
            {
                "fieldname": "weight",
                "columns": 1
            },
            {
                "fieldname": "grade",
                "columns": 1
            }
        ]
    };
    frappe.model.user_settings.save(frm.doctype, "GridView", custom_stock_entry_serial_no).then((r) => {
        frappe.model.user_settings[frm.doctype] = r.message || r;
        frappe.after_ajax(() => {
            frm.fields_dict.custom_stock_entry_serial_no.grid.reset_grid();
            frm.fields_dict.custom_stock_entry_serial_no.grid.refresh();
            // frm.fields_dict.stock_entry_detail.grid.reset_grid();
        });
        frm.refresh_fields("custom_stock_entry_serial_no")
    });

}
        
frappe.ui.form.on('Stock Entry Serial No', {
	form_render(frm, cdt, cdn){
        frm.fields_dict['custom_stock_entry_serial_no'].grid.wrapper.find('.grid-delete-row').addClass('hide');
        frm.fields_dict['custom_stock_entry_serial_no'].grid.wrapper.find('.grid-move-row').addClass('hide')
    }
})