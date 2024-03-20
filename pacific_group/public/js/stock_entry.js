


frappe.ui.form.on('Stock Entry', {
    setup(frm) {
		frm.set_query('batch_no', 'items', function(doc, cdt, cdn) {
			var item = locals[cdt][cdn];
			if(!item.item_code) {
				frappe.throw(__("Please enter Item Code to get Batch Number"));
			} else {
				if (in_list(["Material Transfer for Manufacture", "Manufacture", "Repack", "Send to Subcontractor"], doc.purpose)) {
					var filters = {
						'item_code': item.item_code,
						'posting_date': frm.doc.posting_date || frappe.datetime.nowdate()
					}
				} else {
					var filters = {
						'item_code': item.item_code
					}
				}

				// User could want to select a manually created empty batch (no warehouse)
				// or a pre-existing batch
				// if (frm.doc.purpose != "Material Receipt") {
				// 	filters["warehouse"] = item.s_warehouse || item.t_warehouse;
				// }

				return {
					query : "erpnext.controllers.queries.get_batch_no",
					filters: filters
				}
			}
		})  
        frm.set_query('custom_supplier', 'items', function(doc, cdt, cdn) {
			var item = locals[cdt][cdn];
			if(!item.batch_no) {
				frappe.throw(__("Please enter Batch No to get Batch Number"));
			} else {
                var filters = {
                    'batch_no':item.batch_no
                }

				return {
					query : "pacific_group.customisations.stock_entry.get_supplier",
					filters: filters
				}
			}
		})   
	},

    onload(frm){
        if (frm.doc.work_order && frm.doc.docstatus===0){
       
        frappe.call({
            method: 'pacific_group.whitelisted_func.stock_entry.get_serial_no_data',
            args: {
                work_order: frm.doc.work_order,
            },
            callback: r => {
               
                let scrap_serial_no=""
                let fineshed_serial_no=""
                for(let serial_no_data in r.message.scrap_items){
       
                    scrap_serial_no+=r.message.scrap_items[serial_no_data].slab_no + "\n"
                    if ((r.message.scrap_items).length===serial_no_data){
                        scrap_serial_no = scrap_serial_no.slice(0, -1);
                       var batch_no_1=r.message.scrap_items[serial_no_data].batch_no
                    }
            
                }
                for(let serial_no_finesh in r.message.finesh_items){
       
                    fineshed_serial_no+=r.message.finesh_items[serial_no_finesh].slab_no + "\n"
                    if ((r.message.finesh_items).length===serial_no_finesh){
                        fineshed_serial_no = fineshed_serial_no.slice(0, -1);
                       var batch_no_1=r.message.finesh_items[serial_no_finesh].batch_no
                    }
            
                }

                for (let item_data of  frm.doc.items){
                    if(item_data.is_finished_item && r.message.finesh_items){
                        frappe.model.set_value(item_data.doctype, item_data.name, "serial_no", fineshed_serial_no);
                        frappe.model.set_value(item_data.doctype, item_data.name, "batch_no", r.message.finesh_items[0].batch_no);
                        frappe.model.set_value(item_data.doctype, item_data.name, "qty", r.message.finesh_items.length);
                    }
                    if(item_data.is_scrap_item){
                        if(scrap_serial_no){
                            frappe.model.set_value(item_data.doctype, item_data.name, "serial_no", scrap_serial_no);
                            frappe.model.set_value(item_data.doctype, item_data.name, "batch_no", r.message.scrap_items[0].batch_no);
                            frappe.model.set_value(item_data.doctype, item_data.name, "qty", r.message.scrap_items.length);  
                        }
                        else{
                        frappe.model.set_value(item_data.doctype, item_data.name, "batch_no", r.message.finesh_items[0].batch_no);
                        frappe.model.set_value(item_data.doctype, item_data.name, "qty", 1);
                        }
                    }
                }

            }
        })
    }
    },
    
/// new cod apne
    scan_barcode(frm) {
        if (frm.doc.scan_barcode !== "") {
            update_items(frm);
        }
    }
});

function update_items(frm) {
    const inputString = frm.doc.scan_barcode;

    // Extracting and removing PUR-ORD-2023-00055
    const orderNumberMatch = inputString.match(/PUR-ORD-\d{4}-\d{5}/);
    const orderNumber = orderNumberMatch[0];
    const remainingStringAfterOrderNumber = inputString.replace(orderNumber, "");

    // Extracting and removing supplier name
    const supplierNameMatch = remainingStringAfterOrderNumber.match(/-None-(.*?)-/);
    const supplierName = supplierNameMatch[1];
    const remainingStringAfterSupplier = remainingStringAfterOrderNumber.replace(`-None-${supplierName}-`, "");

    // Extracting batch number and bag number
    const batchAndBagNumberMatch = remainingStringAfterSupplier.match(/-(\d+)-(\d+)$/);
    const batchNumber = batchAndBagNumberMatch[1];
    const bagNumber = batchAndBagNumberMatch[2];
    const itemCode = remainingStringAfterSupplier.replace(`-${batchNumber}-${bagNumber}`, "");

    let order_doc = {
        "order_number": orderNumber,
        "supplier_name": supplierName,
        "batch_number": batchNumber,
        "bag_number": bagNumber,
        "item_code": itemCode
    }
    frappe.call({
        method: 'pacific_group.customisations.stock_entry.get_order_info',
        args: {
            doc: order_doc
        },
        callback: function (r) {
            if (!r.exc) {
                const qty = r.message
                const newItem = {
                    item_code: itemCode,
                    description: itemCode,
                    qty: qty,
                    transfer_qty: qty,
                    batch_no: batchNumber,
                    parentfield: "items",
                    parenttype: "Stock Entry",
                    doctype: "Stock Entry Detail"
                };
                if (frm.doc.items.length > 0 && !frm.doc.items[0].item_code) {
                    const childTableObj = frm.doc.items[0]
                    for (const field in newItem) {
                        childTableObj[field] = newItem[field];
                    }
                }
                else {
                    let itemFound = false;

                    // Check if the item already exists in the items array
                    for (let i = 0; i < frm.doc.items.length; i++) {
                        if (frm.doc.items[i].item_code === itemCode) {
                            itemFound = true;
                            frm.doc.items[i].qty += qty; // Update the quantity
                            break;
                        }
                    }

                    if (!itemFound) {
                        const childTableObj = frappe.model.add_child(frm.doc, "Stock Entry Detail", "items");
                        for (const field in newItem) {
                            childTableObj[field] = newItem[field];
                        }
                    }
                }
                frm.refresh_field("items"); // Refresh the items field

            }
        }
    })

    frm.set_value("scan_barcode", "");
    refresh_field("scan_barcode");
}

frappe.ui.form.on('Stock Entry Detail', {
    fetch_serial_no(frm,cdt,cdn){
        var d = locals[cdt][cdn];
		if(d.item_code) {
			var args = {
				'item_code'			: d.item_code,
				'warehouse'			: cstr(d.s_warehouse) || cstr(d.t_warehouse),
				'transfer_qty'		: d.transfer_qty,
				'serial_no'		: d.serial_no,
				'batch_no'      : d.batch_no,
				'bom_no'		: d.bom_no,
				'expense_account'	: d.expense_account,
				'cost_center'		: d.cost_center,
				'company'		: frm.doc.company,
				'qty'			: d.qty,
				'voucher_type'		: frm.doc.doctype,
				'voucher_no'		: d.name,
				'allow_zero_valuation': 1,
			};

			return frappe.call({
				doc: frm.doc,
				method: "get_item_details",
				args: args,
				callback: function(r) {
					if(r.message) {
						var d = locals[cdt][cdn];
						$.each(r.message, function(k, v) {
							if (v) {
								frappe.model.set_value(cdt, cdn, k, v); // qty and it's subsequent fields weren't triggered
							}
						});
						refresh_field("items");

						let no_batch_serial_number_value = !d.serial_no;
						if (d.has_batch_no && !d.has_serial_no) {
							// check only batch_no for batched item
							no_batch_serial_number_value = !d.batch_no;
						}

						if (no_batch_serial_number_value && !frappe.flags.hide_serial_batch_dialog) {
							erpnext.stock.select_batch_and_serial_no(frm, d);
						}
					}
				}
			});
		}
       

    }
})



