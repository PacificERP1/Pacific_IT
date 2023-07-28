frappe.ui.form.on("Item", {
    refresh: frm => {
        frm.set_df_property('tax_type', 'hidden', 0);
    },

    tax_type:frm =>{
        if (frm.doc.tax_type === "Dynamic Tax") {
            frm.set_df_property('tax_rule', 'hidden', 0);
        }
        else {
            frm.set_df_property('tax_rule', 'hidden', 1);
        }
    },
    service_item : frm => {
        frm.set_df_property('tax_type', 'hidden', 0);
    }
})