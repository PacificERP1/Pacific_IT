
frappe.ui.form.on('Job Card', {
    refresh:function(frm){
        frm.set_df_property('operation_row_number', 'reqd', 0);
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
                                                        var row = frappe.model.add_child(frm.doc, 'custom_stock_entry_serial_no', 'custom_stock_entry_serial_no');
                                                        row.slab_no = serial_number;
                                                        row.batch_no = batch_no;
                                                        row.thickness = thickness;
                                                        row.color_code_name = color;
                                                        row.item_code = item_code;
                                                        row.qty = "1";
                                                        refresh_field('custom_stock_entry_serial_no')
                                                    });
        
                                                    // frm.refresh_field('custom_stock_entry_serial_no');
                                                    frappe.msgprint('Serial numbers created successfully.');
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
        
