


frappe.ui.form.on('Stock Entry', {
    onload(frm){
        frappe.call({
            method: 'pacific_group.whitelisted_func.stock_entry.get_serial_no_data',
            args: {
                work_order: frm.doc.work_order,
            },
            callback: r => {
               
                let serial_no=""
                for(let serial_no_data in r.message){
       
                    serial_no+=r.message[serial_no_data].slab_no + "\n"
                    if ((r.message).length===serial_no_data){
                        serial_no = serial_no.slice(0, -1);
                       var batch_no_1=r.message[serial_no_data].batch_no
                    }
            
                            }

                    var lastIndex = frm.doc.items.length - 1;
                    var lastItem = frm.doc.items[lastIndex];
                    if (lastItem) { 
                        frappe.model.set_value(lastItem.doctype, lastItem.name, "serial_no", serial_no);
                        frappe.model.set_value(lastItem.doctype, lastItem.name, "batch_no", r.message[0].batch_no);
                        frm.refresh_field("items");
                    }
            }
        })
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





