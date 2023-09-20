function comman_area_rate() {
    let route = frappe.get_route()
    
    const doc_list = ['Quotation', 'Sales Order', 'Sales Invoice', 'Delivery Note']
    if (doc_list.includes(route[1])) {

        frappe.ui.form.on(route[1], {
            setup(frm) {
                frm.set_query("uom_factor", 'items', () => {
                    return {
                        filters: {
                            name: ['in', ['Square Foot', 'Square Meter']]
                        }
                    };
                });
            },
        })

        frappe.ui.form.on(route[1]+" Item", {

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
    }
}

frappe.router.on('change', comman_area_rate)

let area_rate = (frm, cdt, cdn) => {
    let item_row = frappe.model.get_doc(cdt, cdn);
    
    frappe.db.get_doc('Item', item_row.item_code).then(doc => {
        var u_fac = doc.uoms.filter(u => u.uom === item_row.uom_factor)

        if (item_row.uom_factor) {
            if (u_fac.length !== 0) {
                frappe.model.set_value(cdt, cdn, 'quantity', (item_row.qty * u_fac[0].conversion_factor));
                frappe.model.set_value(cdt, cdn, 'area_rate', (item_row.rate / u_fac[0].conversion_factor));

            }

            else {
                frappe.msgprint("Please Add UOM In Item Doctype Units of Measure")
            }
        }
    })
};
