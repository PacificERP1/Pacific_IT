// Copyright (c) 2023, Nestorbird and contributors
// For license information, please see license.txt

frappe.ui.form.on('Gate Entry', {
	setup: function(frm){
		frm.get_field('items').grid.cannot_add_rows = true;
		refresh_field('items')
		frm.set_query("po_no", function() {
			return {
                filters: {
                    per_received: ['<', 99],
                    status: ['!=', 'Closed'],
                    docstatus: 1
                }
			};
		});
		

	},

	po_no: function(frm) {
		frappe.call({
			method:"pacific_group.pacific_group.doctype.gate_entry.gate_entry.po_items",
			args:{
				po_no:frm.doc.po_no
			},
			callback(r){
				if (r.message){
					let items=r.message
					frm.doc.items=[]
					if (frm.doc.__islocal){
					for (var item in items)
					{
						if(items[item].qty){
					frm.add_child("items",{"po_no":frm.doc.po_no,"item_code":items[item].item_code,"item_description":items[item].description,"uom":items[item].uom,"po_qty":items[item].qty,"bal_qty":items[item].qty})
					refresh_field("items");
					}
				}
				}
				}
			}
		})
	},
});

frappe.ui.form.on('Gate Entry Item', {
	item_qty(frm, cdt, cdn) {
		let row = frappe.model.get_doc(cdt, cdn);
        frappe.model.set_value(cdt,cdn, 'bal_qty',row.po_qty - row.item_qty)
		refresh_field("item_qty")
	},
})




