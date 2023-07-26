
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