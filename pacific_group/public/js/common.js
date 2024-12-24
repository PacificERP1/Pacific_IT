function comman_area_rate() {
    let route = frappe.get_route()
    
    const doc_list = ['Quotation', 'Sales Order', 'Sales Invoice', 'Delivery Note']
    if (doc_list.includes(route[1])) {

        frappe.ui.form.on(route[1], {
            refresh(frm){
                    frm.set_query("item_code", 'items', () => {
                        return {
                            filters: {
                                item_group: 'FINISHED GOODS',
                                is_sales_item:1,
                                has_variants:0,
                                disabled:0
                                
                            }
                        };
                    });
            }
        })

        frappe.ui.form.on(route[1]+" Item", {
            item_code(frm, cdt, cdn){
                get_area_rate(frm, cdt, cdn);
            },
            qty (frm, cdt, cdn) {
                actual_rate("qty",frm, cdt, cdn);

            },
            uom_factor (frm, cdt, cdn) {
                actual_rate("uom",frm, cdt, cdn);
            },
            area_rate(frm, cdt, cdn){
                actual_amount("area_rate", frm, cdt, cdn)
            },
            quantity(frm, cdt, cdn){
                actual_amount("amount", frm, cdt, cdn);
                
            }
        })
    }
}

frappe.router.on('change', comman_area_rate)

let actual_amount = async (field_name, frm, cdt, cdn) => {
    let item_row = frappe.model.get_doc(cdt, cdn);

    try {
        // Fetch item details only once
        let doc = await frappe.db.get_doc('Item', item_row.item_code);
        
        // Find the relevant UOM factor for the current item row
        let u_fac = doc.uoms.find(u => u.uom === item_row.uom_factor);
        let quantity = item_row.quantity;

        if (!u_fac) {
            frappe.msgprint("Please Add UOM In Item Doctype Units of Measure");
            return; // Exit if UOM factor is missing
        }

        // Compute and update values based on the field_name
        if (field_name === 'area_rate') {
            // Set 'rate' directly if the field updated is 'area_rate'
            let rate = item_row.area_rate * u_fac.conversion_factor;
            await frappe.model.set_value(cdt, cdn, 'rate', rate);
            await frappe.model.set_value(cdt, cdn, 'amount', quantity * item_row.area_rate);
        } else if (field_name === 'amount') {
            // If field_name is 'amount', calculate based on quantity and area_rate
            await frappe.model.set_value(cdt, cdn, 'amount', quantity * item_row.area_rate);
        }

    } catch (error) {
        console.error("Error in actual_amount function: ", error);
    }
}

let get_area_rate = (frm, cdt, cdn) => {
    let item_row = frappe.model.get_doc(cdt, cdn);
    
    frappe.db.get_doc('Item', item_row.item_code).then(doc => {
        var u_fac = doc.uoms.filter(u => u.uom === item_row.uom_factor)
      
        if (item_row.uom_factor ) {          
            if (u_fac.length !== 0) {                
                frappe.model.set_value(cdt, cdn, 'quantity', (item_row.qty * u_fac[0].conversion_factor));
                if(item_row.price_list_rate || item_row.price_list_rate>=0){
                    frappe.model.set_value(cdt, cdn, 'area_rate',item_row.price_list_rate );
                }
                
            }
            
            else {
                frappe.msgprint("Please Add UOM In Item Doctype Units of Measure")
            }
        }
    })
};

let actual_rate = (field_name,frm,cdt,cdn) =>{
    // It is for the actual amount when Qty(SQFT/SQM) filled by user
    let item_row = frappe.model.get_doc(cdt, cdn);
    frappe.db.get_doc('Item', item_row.item_code).then(doc => {
        var u_fac = doc.uoms.filter(u => u.uom === item_row.uom_factor)

        if (item_row.uom_factor) {          
            if (u_fac.length !== 0) {  
                if(field_name=="qty" || field_name == "uom"){
                    frappe.model.set_value(cdt, cdn, 'quantity', (item_row.qty * u_fac[0].conversion_factor));
                }           
                if(field_name=="uom"){
                    frappe.model.set_value(cdt, cdn, 'rate', (item_row.area_rate * u_fac[0].conversion_factor));
                }
            }

            else {
                frappe.msgprint("Please Add UOM In Item Doctype Units of Measure")
            }
        }
    })
}

erpnext.taxes_and_totals.prototype.calculate_totals = function(){
    var me = this;
    var tax_count = this.frm.doc["taxes"] ? this.frm.doc["taxes"].length : 0;
    var sum=0.0
    if (this.frm.doc.services_items && (this.frm.doc.doctype === 'Purchase Order' || this.frm.doc.doctype === 'Purchase Receipt' || this.frm.doc.doctype === 'Purchase Invoice' || this.frm.doc.doctype === 'Quotation' || this.frm.doc.doctype === 'Sales Order' || this.frm.doc.doctype === 'Sales Invoice')){	
        this.frm.doc.services_items.map(item=>{
            if (item.service_charges){
                sum += flt(item.service_charges)
            }
        })
    }
    this.frm.doc.grand_total = (flt(tax_count
        ? this.frm.doc["taxes"][tax_count - 1].total + flt(this.frm.doc.rounding_adjustment)
        : this.frm.doc.net_total) + sum)
        
    if(in_list(["Quotation", "Sales Order", "Delivery Note", "Sales Invoice", "POS Invoice"], this.frm.doc.doctype)) {
        this.frm.doc.base_grand_total = (this.frm.doc.total_taxes_and_charges) ?
            flt(this.frm.doc.grand_total * this.frm.doc.conversion_rate) : this.frm.doc.base_net_total;
    } else {
        // other charges added/deducted
        this.frm.doc.taxes_and_charges_added = this.frm.doc.taxes_and_charges_deducted = 0.0;
        if(tax_count) {
            $.each(this.frm.doc["taxes"] || [], function(i, tax) {
                if (in_list(["Valuation and Total", "Total"], tax.category)) {
                    if(tax.add_deduct_tax == "Add") {
                        me.frm.doc.taxes_and_charges_added += flt(tax.tax_amount_after_discount_amount);
                    } else {
                        me.frm.doc.taxes_and_charges_deducted += flt(tax.tax_amount_after_discount_amount);
                    }
                }
            });

            frappe.model.round_floats_in(this.frm.doc,
                ["taxes_and_charges_added", "taxes_and_charges_deducted"]);
        }

        this.frm.doc.base_grand_total = flt((this.frm.doc.taxes_and_charges_added || this.frm.doc.taxes_and_charges_deducted) ?
            flt(this.frm.doc.grand_total * this.frm.doc.conversion_rate) : this.frm.doc.base_net_total);

        this.set_in_company_currency(this.frm.doc,
            ["taxes_and_charges_added", "taxes_and_charges_deducted"]);
    }

    this.frm.doc.total_taxes_and_charges = flt(this.frm.doc.grand_total - this.frm.doc.net_total
        - flt(this.frm.doc.rounding_adjustment), precision("total_taxes_and_charges"));

    this.set_in_company_currency(this.frm.doc, ["total_taxes_and_charges", "rounding_adjustment"]);

    // Round grand total as per precision
    frappe.model.round_floats_in(this.frm.doc, ["grand_total", "base_grand_total"]);

    // rounded totals
    this.set_rounded_total();
}
