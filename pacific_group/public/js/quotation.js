frappe.ui.form.on('Quotation', {
	setup(frm) {
		frm.set_query('service_item', 'services_items', () => {
			return {
				filters: {
					service_item: 1
				}
			}
		})
    },
    
    setup(frm) {
        frm.set_query("uom_factor", 'items', () => {
            return {
                filters: {
                    name: ['in', ['Square Foot', 'Square Meter']]
                }
            };
        });
	},

	onload:function(frm){
		if (frm.doc.__islocal) {
            frappe.db.get_list('Item',{filters: {"service_item": 1}}).then(records => {
                records.map(item => {
                    let row = frm.add_child('services_items',{})
                    frappe.model.set_value(row.doctype, row.name, 'service_item', item.name)
                })
                refresh_field('items')
            })
        }
	},

	refresh: function(frm) {
        cur_frm.add_custom_button(__('Proforma Invoice'), frm.cscript["Make Proforma Invoice"], __('Create'));
	},
	quotation: function(frm){
		
	}
});

cur_frm.cscript['Make Proforma Invoice'] = function() {
	frappe.model.open_mapped_doc({
		method: "pacific_group.pacific_group.doctype.proforma_invoice.proforma_invoice.make_proforma_invoice",
		frm: cur_frm
	})
}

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
                        frappe.model.set_value(taxes_table.doctype, taxes_table.name, 'service_price', row.service_charges);
                        refresh_field('taxes');
                    }
                }
            }
        // }
        })
    },
    service_item(frm,cdt,cdn){
        var row = frappe.model.get_doc(cdt, cdn)
        frappe.call({
            method:"pacific_group.customisations.custom_purchase_invoice.get_account_head",
            args:{
                row:row,
                company:frm.doc.company  
            },
            callback : function(r){
                if (r.message){
                    frappe.model.set_value(cdt, cdn, 'account_head',r.message) 
                }
            }
        })
        
        let filtered_item=frm.doc.services_items.filter(item => item.idx!=row.idx)
        for (var item in filtered_item){
            if (frm.doc.services_items[item].service_item===row.service_item){
                cur_frm.get_field("services_items").grid.grid_rows[row.idx-1].remove()
                refresh_field("services_items")
                frappe.throw("You can't enter dupicate service item")
            }
        }      
    }
})
frappe.ui.form.on('Quotation Item', {
	qty (frm, cdt, cdn) {
		area_rate(frm, cdt, cdn);
	},

	uom_factor (frm, cdt, cdn) {
		area_rate(frm, cdt, cdn);
	},

	rate (frm, cdt, cdn) {
		area_rate(frm, cdt, cdn);
	}
})

let area_rate = (frm, cdt, cdn) => {
    let item_row = frappe.model.get_doc(cdt, cdn);

    frappe.db.get_list('UOM Conversion Detail', {
        filters: {
            parent: item_row.item_code,
            uom: item_row.uom_factor
        },
        fields: ["name", "conversion_factor"]
    }).then((record) => {

        if (record.length !== 0) {
            frappe.model.set_value(cdt, cdn, 'quantity', (item_row.qty * record[0].conversion_factor));
            frappe.model.set_value(cdt, cdn, 'area', (item_row.rate / record[0].conversion_factor));
        } 

        else {
            frappe.msgprint("Please Add UOM In Item Doctype Units of Measure")
        }
        
    });
};
