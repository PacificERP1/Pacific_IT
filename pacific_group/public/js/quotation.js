frappe.ui.form.on('Quotation', {
	// setup: function(frm) {
	// 	frm.custom_make_buttons = {
	// 		'Performa Invoice': 'Performa Invoice'
	// 	}
	// },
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