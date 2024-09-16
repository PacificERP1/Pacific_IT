frappe.ui.form.on('Purchase Receipt', {
    setup(frm) {
        frm.set_query('service_item', 'services_items', () => {
            return {
                filters: {
                    service_item: 1
                }
            };
        });
    },
    validate(frm) {
        check_inspection_required(frm);  
    }
});

frappe.ui.form.on("Services Items", {
    service_charges (frm, cdt, cdn) {
        var row = frappe.model.get_doc(cdt, cdn)
        let all_items_data=frm.doc.services_items.filter(item => item.account_head === row.account_head)
        frappe.call({
            method : 'pacific_group.customisations.custom_purchase_invoice.services_charges',
            args : {
                "row" : all_items_data,
                "item" : frm.doc.items,
            },
            callback : function(r) {
                if (r.message) {
                    if (row.account_head){
                    for (var item in frm.doc.taxes){
                        if ((frm.doc.taxes[item].account_head===row.account_head)&& (frm.doc.taxes[item].charge_type===row.charge_type)){
                            cur_frm.get_field("taxes").grid.grid_rows[item].remove()
                        }
                    }
                    var taxes_table = frm.add_child('taxes');
                    frappe.model.set_value(taxes_table.doctype, taxes_table.name, 'tax_amount', r.message[0]);
                    frappe.model.set_value(taxes_table.doctype, taxes_table.name, 'charge_type', 'Actual');
                    frappe.model.set_value(taxes_table.doctype, taxes_table.name, 'account_head', r.message[1]);
                    // frappe.model.set_value(taxes_table.doctype, taxes_table.name, 'service_item', row.service_item);
                    frappe.model.set_value(taxes_table.doctype, taxes_table.name, 'service_price', row.service_charges);
                    refresh_field('taxes');}
                }
                }
                })
            },
    service_item(frm, cdt, cdn) {
        var row = frappe.model.get_doc(cdt, cdn);
        
        frappe.call({
            method: "pacific_group.customisations.custom_purchase_invoice.get_account_head",
            args: {
                row: row,
                company: frm.doc.company  
            },
            callback: function(r) {
                if (r.message) {
                    frappe.model.set_value(cdt, cdn, 'account_head', r.message);
                }
            }
        });
        let filtered_item = frm.doc.services_items.filter(item => item.idx != row.idx);
        for (var item of filtered_item) {
            if (item.service_item === row.service_item) {
                cur_frm.get_field("services_items").grid.grid_rows[row.idx - 1].remove();
                refresh_field("services_items");
               // frappe.throw("You can't enter dupicate service item")
            }
        }
    }
});

frappe.ui.form.on("Purchase Receipt Item", {
    item_code(frm, cdt, cdn) {
        get_tax_amount(frm, cdt, cdn);
        check_inspection_required(frm);  
    },
    qty(frm, cdt, cdn) {
        get_tax_amount(frm, cdt, cdn);
    },
    rate(frm, cdt, cdn) {
        get_tax_amount(frm, cdt, cdn);
    },
    items_remove(frm) {  
        check_inspection_required(frm); 
    }
});

let get_tax_amount = async (frm, cdt, cdn) => {
    let item_row = frappe.model.get_doc(cdt, cdn);
    setTimeout(() => {
        frappe.call({
            method: 'pacific_group.customisations.custom_purchase_invoice.item_tax',
            args: {
                'item_row': item_row,
                'tax_category': frm.doc.tax_category
            },
            callback: function(r) {
                if (frm.doc.tax_category === 'Out-State' && frm.doc.taxes_and_charges !== '') {
                    frappe.model.set_value(cdt, cdn, 'igst', r.message['max_per']);
                    frappe.model.set_value(cdt, cdn, 'igst_amt', r.message['max_amt']);
                } else if (frm.doc.tax_category === 'In-State' && frm.doc.taxes_and_charges !== '') {
                    frappe.model.set_value(cdt, cdn, 'sgst', r.message['min_per']);
                    frappe.model.set_value(cdt, cdn, 'sgst_amt', r.message['min_amt']);
                    frappe.model.set_value(cdt, cdn, 'cgst', r.message['min_per']);
                    frappe.model.set_value(cdt, cdn, 'cgst_amt', r.message['min_amt']);
                }
            }
        });
    }, 2000);
}

let check_inspection_required = (frm) => {
    let inspection_required = false;
    
    let promises = frm.doc.items.map(item => {
        return frappe.call({
            method: 'frappe.client.get_value',
            args: {
                doctype: 'Item',
                filters: { item_code: item.item_code },
                fieldname: ['inspection_required_before_purchase']  
            }
        }).then(r => {
            if (r.message && r.message.inspection_required_before_purchase) {
                inspection_required = true;
            }
        });
    });
    Promise.all(promises).then(() => {
        frm.set_value('custom_inspection_required_before_purchase', inspection_required ? 1 : 0);
        refresh_field('custom_inspection_required_before_purchase');
    });
};
