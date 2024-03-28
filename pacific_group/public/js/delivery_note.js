frappe.ui.form.on("Delivery Note", {
    refresh(frm){
        if(frm.doc.docstatus===1){
            let hidden_buttons = ["Shipment", "Installation Note", "Sales Return", "Subscription"];
            setTimeout(()=>{
                hidden_buttons.map(button_name => {
                    frm.remove_custom_button(button_name,'Create');
                });
            },1500)
        }
        else if(frm.doc.docstatus===0){
            setTimeout(()=>{
                hidden_buttons.map(button_name => {
                    frm.remove_custom_button(button_name,'Create');
                });
                $("[data-label='Get%20Items%20From']").hide()
            },500)
        }
        if (! frappe.user.has_role("Admin") || (! frappe.user.has_role("Sales Master Manager")) && frappe.session.user!="Administrator"){
            let hidden_field = ['section_break1']
            hidden_field.map(field => {
                frm.set_df_property(field, 'hidden', 1)
            })            
        }
    }
})