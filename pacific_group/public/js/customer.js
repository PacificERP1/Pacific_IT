frappe.ui.form.on("Customer", {
    refresh(frm){
        if (! frappe.user.has_role("Admin") || (! frappe.user.has_role("Sales Master Manager")) && frappe.session.user!="Administrator"){
            let hidden_field = ['section_break1']
            hidden_field.map(field => {
                frm.set_df_property(field, 'hidden', 1)
            })            
        }
    }
})