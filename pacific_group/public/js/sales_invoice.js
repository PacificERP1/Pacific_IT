frappe.ui.form.on("Sales Invoice", {
    refresh : frm => {
        if (frm.doc.same_as_buyer === 0) {
            frm.set_df_property('buyer_name', 'hidden', 1);
        }
    },
    same_as_buyer : frm => {
        if (frm.doc.same_as_buyer === 1) {
            frm.set_df_property('buyer_name', 'hidden', 0);
        }
        else {
            frm.set_df_property('buyer_name', 'hidden', 1);
        }
    }
})