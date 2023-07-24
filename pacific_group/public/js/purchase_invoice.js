frappe.ui.form.on("Purchase Invoice" , {
    // refresh : frm => {
    // }
})

frappe.ui.form.on("Services Items", {
    service_charges (frm, cdt, cdn) {
        var row = frappe.model.get_doc(cdt, cdn)
        frappe.call({
            method : 'pacific_group.customisations.custom_purchase_invoice.services_charges',
            args : {
                "row" : row,
                "item" : frm.doc.items,
                "company" : frm.doc.company
            },
            callback : function(r) {
                var taxes_table = frm.add_child('taxes');
                taxes_table.tax_amount = r.message[0];
                taxes_table.charge_type = 'Actual';
                taxes_table.account_head = r.message[1];
                refresh_field('taxes');
            }
        })
    }
})

// frappe.ui.form.on("Services Items", {
//     service_charges(frm, cdt, cdn) {
//         let row = frappe.model.get_doc(cdt, cdn)

//         frappe.db.get_doc('Item',row.service_item).then(doc =>{
//             if (doc.tax_type === 'Dynamic Tax') {
//                 let tax_value = []
//                 frm.doc.items.map(item =>{
//                     frappe.db.get_doc('Item Tax Template', item.item_tax_template).then( tax => {
//                         tax.taxes.map(all_tax => {
//                             tax_value.push(all_tax.tax_rate)
//                         })
//                         if (doc.tax_rule === 'Minimum Tax') {

//                         }
//                         else {

//                         }
//                     })
//                 })
//             }
//             else{
//                 doc.taxes.map(item_tax => {
//                     frappe.db.get_doc('Item Tax Template', item_tax.item_tax_template).then( st_tax => {
//                         let item_tax_value = []
//                         st_tax.taxes.map(all_tax => {
//                             item_tax_value.push(all_tax.tax_rate)
//                         })
//                         // tax_value.forEach(r => {
//                         //     console.log(r,"99999999999999999999")
//                         // })
//                     })
                   
//                 })
//             }
//         })
//     }
// })
