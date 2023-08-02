frappe.ui.form.on("Purchase Order", {
    setup(frm) {
		frm.set_query('service_item', 'services_items', () => {
			return {
				filters: {
					service_item: 1
				}
			}
		})
	},
    refresh : frm => {
        if (frm.doc.__islocal && frm.doc.items.length >0 && frm.doc.items[0].item_code) {
            frm.call({
                method : 'pacific_group.customisations.custom_purchase_invoice.get_doc',
                args : {
                    doc : frm.doc
                },
                callback : function (data) {
                    console.log(data.message,".............................3222222323")
                    // frappe.model.set_value(cdt, cdn, 'schedule_date', frm.doc.schedule_date)
                    // var table = frm.add_child("items");
                    //     if (frm.doc.tax_category === 'Out-State') {

                    //         frappe.model.set_value(table.doctype, table.name, 'igst', data.message['max_per'])
                    //         frappe.model.set_value(table.doctype, table.name, 'igst_amt', data.message['max_amt'])
                    //     }
                    //     else if (frm.doc.tax_category === 'In-State') {
                    //         frappe.model.set_value(table.doctype, table.name, 'sgst', data.message['min_per'])
                    //         frappe.model.set_value(table.doctype, table.name, 'sgst_amt', data.message['min_amt'])
                    //         frappe.model.set_value(table.doctype, table.name, 'cgst', data.message['min_per'])
                    //         frappe.model.set_value(table.doctype, table.name, 'cgst_amt', data.message['min_amt'])
                    //     }
                    // refresh_field('items');
                }
            })
            // frm.doc.items.length >0 && frm.doc.items[0].item_code && frm.doc.items.map(item =>{
                // console.log(item,"222222222222222222222")
                // get_tax_amount(frm, item.doctype, item.name)   
            // })
        }
    }
})

frappe.ui.form.on("Services Items", {
    service_charges (frm, cdt, cdn) {
        var row = frappe.model.get_doc(cdt, cdn)
        frappe.call({
            method : 'pacific_group.customisations.custom_purchase_invoice.services_charges',
            args : {
                "row" : row,
                "item" : frm.doc.items,
            },
            callback : function(r) {
                if (r.message) {
                    var taxes_table = frm.add_child('taxes');
                    frappe.model.set_value(taxes_table.doctype, taxes_table.name, 'tax_amount', r.message[0]);
                    frappe.model.set_value(taxes_table.doctype, taxes_table.name, 'charge_type', 'Actual');
                    frappe.model.set_value(taxes_table.doctype, taxes_table.name, 'account_head', r.message[1]);
                    frappe.model.set_value(taxes_table.doctype, taxes_table.name, 'service_item', row.service_item);
                    frappe.model.set_value(taxes_table.doctype, taxes_table.name, 'service_price', row.service_charges);
                    refresh_field('taxes');
                }
            }
        })
    }
})

frappe.ui.form.on("Purchase Order Item", {
    item_code (frm, cdt, cdn) {
		get_tax_amount(frm, cdt, cdn)
    },
    qty(frm, cdt, cdn) {
		get_tax_amount(frm, cdt, cdn)
	},
    rate(frm, cdt, cdn) {
		get_tax_amount(frm, cdt, cdn)
	},
})

let get_tax_amount = async (frm, cdt, cdn) => {
	let item_row = frappe.model.get_doc(cdt, cdn);
    setTimeout(()=> {
        frappe.call({
            method : 'pacific_group.customisations.custom_purchase_invoice.item_tax',
            args : {
                'item_row' : item_row,
                'tax_category': frm.doc.tax_category
            },
            callback : function(r) {
                frappe.model.set_value(cdt, cdn, 'schedule_date', frm.doc.schedule_date)
               
                if (frm.doc.tax_category === 'Out-State' && frm.doc.taxes_and_charges !== '') {
                    frappe.model.set_value(cdt, cdn, 'igst', r.message['max_per'])
                    frappe.model.set_value(cdt, cdn, 'igst_amt', r.message['max_amt'])
                }
                else if (frm.doc.tax_category === 'In-State' && frm.doc.taxes_and_charges !== '') {
                    frappe.model.set_value(cdt, cdn, 'sgst', r.message['min_per'])
                    frappe.model.set_value(cdt, cdn, 'sgst_amt', r.message['min_amt'])
                    frappe.model.set_value(cdt, cdn, 'cgst', r.message['min_per'])
                    frappe.model.set_value(cdt, cdn, 'cgst_amt', r.message['min_amt'])
                }
            }
        })
    }, 2000);
}
        