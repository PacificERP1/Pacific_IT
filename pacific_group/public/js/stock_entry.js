


// frappe.ui.form.on('Stock Entry', {
    
// /// new cod apne
//     scan_barcode(frm) {
//         if (frm.doc.scan_barcode !== "") {
//             update_items(frm);
//         }
//     }
// });

// function update_items(frm) {
//     const inputString = frm.doc.scan_barcode;

//     // Extracting and removing PUR-ORD-2023-00055
//     const orderNumberMatch = inputString.match(/PUR-ORD-\d{4}-\d{5}/);
//     const orderNumber = orderNumberMatch[0];
//     const remainingStringAfterOrderNumber = inputString.replace(orderNumber, "");

//     // Extracting and removing supplier name
//     const supplierNameMatch = remainingStringAfterOrderNumber.match(/-None-(.*?)-/);
//     const supplierName = supplierNameMatch[1];
//     const remainingStringAfterSupplier = remainingStringAfterOrderNumber.replace(`-None-${supplierName}-`, "");

//     // Extracting batch number and bag number
//     const batchAndBagNumberMatch = remainingStringAfterSupplier.match(/-(\d+)-(\d+)$/);
//     const batchNumber = batchAndBagNumberMatch[1];
//     const bagNumber = batchAndBagNumberMatch[2];
//     const itemCode = remainingStringAfterSupplier.replace(`-${batchNumber}-${bagNumber}`, "");

//     let order_doc = {
//         "order_number": orderNumber,
//         "supplier_name": supplierName,
//         "batch_number": batchNumber,
//         "bag_number": bagNumber,
//         "item_code": itemCode
//     }
//     frappe.call({
//         method: 'pacific_group.customisations.stock_entry.get_order_info',
//         args: {
//             doc: order_doc
//         },
//         callback: function (r) {
//             if (!r.exc) {
//                 const qty = r.message
//                 const newItem = {
//                     item_code: itemCode,
//                     description: itemCode,
//                     qty: qty,
//                     transfer_qty: qty,
//                     batch_no: batchNumber,
//                     parentfield: "items",
//                     parenttype: "Stock Entry",
//                     doctype: "Stock Entry Detail"
//                 };
//                 if (frm.doc.items.length > 0 && !frm.doc.items[0].item_code) {
//                     const childTableObj = frm.doc.items[0]
//                     for (const field in newItem) {
//                         childTableObj[field] = newItem[field];
//                     }
//                 }
//                 else {
//                     let itemFound = false;

//                     // Check if the item already exists in the items array
//                     for (let i = 0; i < frm.doc.items.length; i++) {
//                         if (frm.doc.items[i].item_code === itemCode) {
//                             itemFound = true;
//                             frm.doc.items[i].qty += qty; // Update the quantity
//                             break;
//                         }
//                     }

//                     if (!itemFound) {
//                         const childTableObj = frappe.model.add_child(frm.doc, "Stock Entry Detail", "items");
//                         for (const field in newItem) {
//                             childTableObj[field] = newItem[field];
//                         }
//                     }
//                 }
//                 frm.refresh_field("items"); // Refresh the items field

//             }
//         }
//     })

//     frm.set_value("scan_barcode", "");
//     refresh_field("scan_barcode");
// }








frappe.ui.form.on('Stock Entry', {
    onload: function(frm) {
        if (frm.doc.stock_entry_type === 'Manufacture' && frm.doc.work_order) {
                // frappe.call({
                //     method: 'pacific_group.whitelisted_func.stock_entry.get_work_order',
                //     args: {
                //         work_order: frm.doc.work_order
                //     },
                //     callback: function(r) {
                //         if (r.message && r.message.custom_item_details) {
                //             frm.clear_table('items');
                //             $.each(r.message.custom_item_details, function(i, item) {
                //                 var row = frappe.model.add_child(frm.doc, 'Stock Entry Detail', 'items');
                //                 console.log(row)
                //                 row.slab_no = item.serial_no;
                //                 row.batch_no = item.batch_no; 
                //                 row.item_code = item.item_code;
                //                 row.item_group = item.item_group; 
                //                 row.item_name = item.color_code_name;
                //                 row.qty = item.qty;
                //             });
                //             frm.refresh_field('items');
                //         }
                //     }
                // });
            }
    }
});