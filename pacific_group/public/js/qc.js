frappe.ui.form.on('Quality Inspection', {
    // refresh : frm => {
    // },
})

frappe.ui.form.on("Quality Inspection Reading", {
    specification (frm, cdt, cdn) {
        // quality_qty(frm, cdt, cdn)
    },
    item_status (frm, cdt, cdn) {
        quality_qty(frm, cdt, cdn)
    },
    bag_weight (frm, cdt, cdn) {
        quality_qty(frm, cdt, cdn)
    },
})

let quality_qty = async (frm, cdt, cdn) => {
    if (frm.doc.reference_name) {
        let child_val = frappe.model.get_doc(cdt, cdn);
        var sum = 0.0
        var sub = 0.0
        if (child_val.item_status === 'Yes') {
            frm.doc.readings.map(r=>{
                console.log(r.bag_weight)
                sum += r.bag_weight
            })
            frm.set_value('sample_size' , sum)
        }
        else {
            sub = frm.doc.sample_size - child_val.bag_weight
            frm.set_value('sample_size' , sub)
        }
    }
}