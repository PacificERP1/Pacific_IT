frappe.ui.form.on("Customer", {
    refresh(frm){
        if (! frappe.user.has_role("Admin") || (! frappe.user.has_role("Sales Master Manager")) && frappe.session.user!="Administrator"){
            let hidden_field = ['section_break1']
            hidden_field.map(field => {
                frm.set_df_property(field, 'hidden', 1)
            })            
        }
    },
    custom_address_name_: function (frm) {
        if (frm.doc.custom_address_name_) {
            frappe.call({
                method: "frappe.contacts.doctype.address.address.get_address_display",
                args: {
                    address_dict: frm.doc.custom_address_name_,
                },
                callback: function (r) {
                    if (r.message) {

                        frappe.db.get_value("Address", frm.doc.custom_address_name_, "address_title", (value) => {
                            let address_title = value.address_title ? value.address_title + '\n' : '';
    
                            let address_without_br = r.message.replace(/<br\s*\/?>/gi, '\n');
                            let address_without_gst = address_without_br.split('\n')
                                .filter(line => !line.startsWith("GSTIN"))
                                .join('\n');
                            
                        
                            let full_address = address_title + address_without_gst;
    
                        
                            frm.set_value("custom_address_details", full_address);
                        });
                    }
                },
            });
        }
    
        if (!frm.doc.custom_address_name_) {
            frm.set_value("custom_address_details", "");
        }
    },
    
})