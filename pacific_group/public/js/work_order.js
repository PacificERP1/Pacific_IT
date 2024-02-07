frappe.ui.form.on('Work Order', {
    custom_get_slab_no: function(frm) {
        appendRowsOnClick(frm);
    }
});

function calculateIndexLengthAndAddRows(frm) {
    var from = frm.doc.custom_slab_no_from;
    var to = frm.doc.custom_slab_no_to;

    frappe.call({
        method: "pacific_group.whitelisted_func.stock_entry.get_serial_numbers",
        args: {
            "from_": from,
            "to": to,
            "item_code": frm.doc.production_item,
            "qty": frm.doc.qty,
        },
        callback: function (r) {
            if (r.message) {

                for (var i = 0; i < r.message.length; i++) {
                    var row = frm.add_child('custom_stock_entry_serial_no');
                    row.slab_no = r.message[i]['name'];
                    row.batch_no = r.message[i][2];
                    row.item_code = r.message[i][1];
                }

                frm.refresh_field('custom_stock_entry_serial_no');
            }
        }
    });
}

function appendRowsOnClick(frm) {
    calculateIndexLengthAndAddRows(frm);
}
