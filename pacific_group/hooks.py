from . import __version__ as app_version

app_name = "pacific_group"
app_title = "Pacific Group"
app_publisher = "Nestorbird"
app_description = "Customized App for Pacific Group"
app_email = "info@nestorbird.com"
app_license = "MIT"

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
app_include_css = "/assets/pacific_group/css/print.css"
app_include_js = ["pacific.bundle.js",
                  "/assets/pacific_group/js/common.js"
                  ]

# include js, css files in header of web template
# web_include_css = "/assets/pacific_group/css/pacific_group.css"
# web_include_js = "/assets/pacific_group/js/pacific_group.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "pacific_group/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
	"Quotation" : "public/js/quotation.js",
	"Item" : "public/js/item.js",
	"Purchase Invoice" : "public/js/purchase_invoice.js",
	"Purchase Order" : "public/js/purchase_order.js",
	"Purchase Receipt" : "public/js/purchase_receipt.js",
	"Quality Inspection" : "public/js/qc.js",
    "Stock Entry": "public/js/stock_entry.js",
    "Sales Order" : "public/js/sales_order.js",
    "Sales Invoice" : "public/js/sales_invoice.js",
    "Packing Slip" : "public/js/paking_slip.js",
    "Work Order" : "public/js/work_order.js",
    "Job Card" : "public/js/job_card.js",
    "Lead" : "public/js/lead.js",
    "Customer" : "public/js/customer.js",
    "Delivery Note" : "public/js/delivery_note.js",
    # "Item" : "public/js/default_item_group.js"
}
doctype_list_js = {"Item" : "public/js/item_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
#	"methods": "pacific_group.utils.jinja_methods",
#	"filters": "pacific_group.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "pacific_group.install.before_install"
# after_install = "pacific_group.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "pacific_group.uninstall.before_uninstall"
# after_uninstall = "pacific_group.uninstall.after_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "pacific_group.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
#	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
permission_query_conditions = {
    "Lead": "pacific_group.customisations.permission_query.get_permission_query_conditions_for_lead_list",
    "Customer": "pacific_group.customisations.permission_query.get_permission_query_conditions_for_customer_list",
    "Opportunity": "pacific_group.customisations.permission_query.get_permission_query_conditions_for_opportunity_list",
    "Quotation": "pacific_group.customisations.permission_query.get_permission_query_conditions_for_quotation_list",
    "Sales Order": "pacific_group.customisations.permission_query.get_permission_query_conditions_for_sales_order_list",
    "Sales Person": "pacific_group.customisations.permission_query.get_permission_query_conditions_for_sales_person_list",
    "Address": "pacific_group.customisations.permission_query.get_permission_query_conditions_for_address_list",
    "Contact": "pacific_group.customisations.permission_query.get_permission_query_conditions_for_contact_list"
}
#
# has_permission = {
#	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
#	"ToDo": "custom_app.overrides.CustomToDo"
# }

override_doctype_dashboards = {
	"Quotation": "pacific_group.override_doctype_dashboards.quotation_dashboard.get_data"
}

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	# "*": {
	# 	"on_update": "method",
	# 	"on_cancel": "method",
	# 	"on_trash": "method"
	# }

    "Purchase Invoice" : {
        "validate" : "pacific_group.customisations.purchase_invoice.set_mode_of_transport"
    },
   
    "Purchase Receipt" : {
        "on_submit" : "pacific_group.customisations.landed_cost_voucher.landed_cost_entry",
        "validate" : "pacific_group.customisations.purchase_reciept.validate"
    },
    "Quality Inspection":{
        "on_submit":"pacific_group.customisations.quality_inspection.on_submit"
    },
    "Work Order":{
        "validate":"pacific_group.customisations.custom_work_order.autoname"
    },
    "Stock Entry":{
    #     "before_save" : "pacific_group.whitelisted_func.stock_entry.validate",
        # "validate" : "pacific_group.whitelisted_func.stock_entry.validate",
        "on_submit" :"pacific_group.whitelisted_func.stock_entry.update_serial_no"
    },

    "Job Card":{
         "validate" : "pacific_group.customisations.custom_job_card.validate",
         "on_submit" : "pacific_group.customisations.custom_job_card.create_job_card"
         },
    "Customer":{
         "after_insert" : "pacific_group.customisations.customer.after_insert"
         },
    "Sales Invoice":{
         "validate" : "pacific_group.customisations.sales_invoice.validate"
         },
    "Packing Slip":{
         "validate" : "pacific_group.customisations.packing_slip.validate"
         },
    "Delivery Note":{
         "on_submit" : "pacific_group.customisations.delivery_note.on_submit"
         }  


    
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
#	"all": [
#		"pacific_group.tasks.all"
#	],
#	"daily": [
#		"pacific_group.tasks.daily"
#	],
#	"hourly": [
#		"pacific_group.tasks.hourly"
#	],
#	"weekly": [
#		"pacific_group.tasks.weekly"
#	],
#	"monthly": [
#		"pacific_group.tasks.monthly"
#	],
# }

# Testing
# -------

# before_tests = "pacific_group.install.before_tests"

# Overriding Methods
# ------------------------------
#
override_whitelisted_methods = {
	# "frappe.desk.doctype.event.event.get_events": "pacific_group.event.get_events"
    "erpnext.controllers.stock_controller.make_quality_inspections": "pacific_group.customisations.quality_inspection.quality_check",
    "erpnext.stock.doctype.delivery_note.delivery_note.make_packing_slip": "pacific_group.customisations.stock_entry.make_packing_slip",
    "erpnext.manufacturing.doctype.work_order.work_order.make_stock_entry" : "pacific_group.whitelisted_func.stock_entry.make_stock_entry",
    "erpnext.controllers.accounts_controller.update_child_qty_rate" : "pacific_group.whitelisted_func.account_controller.custom_update_child_qty_rate"
}
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
#	"Task": "pacific_group.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]


# User Data Protection
# --------------------

# user_data_fields = [
#	{
#		"doctype": "{doctype_1}",
#		"filter_by": "{filter_by}",
#		"redact_fields": ["{field_1}", "{field_2}"],
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_2}",
#		"filter_by": "{filter_by}",
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_3}",
#		"strict": False,
#	},
#	{
#		"doctype": "{doctype_4}"
#	}
# ]

# Authentication and authorization
# --------------------------------
# auth_hooks = [
#	"pacific_group.auth.validate"
# ]

fixtures = [
    "Client Script",
    {
        "dt": "Custom Field",
        "filters": {
            "name": [
                "in",
                [
                    "Purchase Invoice-mode_of_transport",
                    "Purchase Invoice-custom_mode_of_transport",
                    "Purchase Receipt-custom_mode_of_transport",
                    "Purchase Order-custom_mode_of_transport",
                    "Job Card-custom_stock_entry_serial_no",
                    "Job Card-custom_thickness",
                    "Job Card-custom_slab_no_to",
                    "Job Card-custom_color",
                    "Job Card-custom_get_slab_no",
                    "Job Card-custom_slab_no_from",
                    "Job Card-custom_batch_no",
                    "Job Card-custom_section_break_xi6pn",
                    "Job Card-custom_column_break_tny3j",
                    "Job Card-custom_length",
                    "Job Card-custom_width",
                    "Job Card-custom_weight",
                    "Job Card-custom_column_break_ri5cm",
                    "Job Card-custom_section_break_wzob3",
                   
                    
                    
                    
                    
                    "Work Order-main-field_order",
                    "Work Order-custom_column_break_xqrz0",
                    "Serial No-custom_width",
                    "Serial No-custom_length",
                    "Serial No-custom_remarks",
                    "Serial No-custom_defects",
                    "Serial No-custom_thickness",
                    "Serial No-custom_color_code",
                    "Serial No-custom_custom_numeric_part",
                    "Work Order-custom_get_slab_no",
                    "Work Order-custom_section_break_k6vwm",
                    "Work Order-custom_section_break_a4ocs",
                    "Work Order-custom_stock_entry_serial_no",
                    "Serial No-custom_thickness",
                    "Serial No-custom_color_code",
                    
                    
                    "custom_batch_no",
                    "Work Order-custom_slab_no_from",
                    "Work Order-custom_slab_no_to",
                    "Work Order-custom_color",
                    "Work Order-custom_thickness",
                    "custom_remarks",
                    "custom_defects",
                    "custom_tickness",
                    "custom_color_code__name",
                    "custom_slab_no_to",
                    "custom_slab_no_from",
                    "custom_section_break_aex5j",
                    "custom_column_break_tbzza",
                    "custom_stock_entry_serial_no",
                    "custom_finished_goods",
                    "custom_semi_finished_good",
                    "custom_moulding_date",
                    "custom_item_details",
                    "Work Order-custom_finished_goods",
                    "Work Order-custom_semi_finished_good",
                    "Work Order-custom_moulding_date",
                    "Work Order-custom_moulding_number",
                    
                    
                    "Work Order-custom_creation_of_job_card__polishing",
                    "Work Order-custom_quantity_in_sqm",
                    "Work Order-custom_finished_good",
                    "Company-cin_no",
                    "Sales Invoice-place_of_receipt_of_pre_carrie",
                    "Sales Invoice-port_of_discharge",
                    "Purchase Invoice-services_item",
                    "Purchase Invoice-services_items",
                    "Item-tax_type",
                    "Item-column_break_c8htu",
                    "Item-tax_rule",
                    "Item-section_break_c5lsp",
                    "Purchase Order-services_item",
                    "Purchase Order-services_items",
                    "Purchase Receipt-services_item",
                    "Purchase Receipt-services_items",
                    "Purchase Order Item-tax_and_charges",
                    "Purchase Order Item-sgst",
                    "Purchase Order Item-sgst_amt",
                    "Purchase Order Item-column_break_hej44",
                    "Purchase Order Item-cgst",
                    "Purchase Order Item-cgst_amt",
                    "Purchase Order Item-column_break_ai3sg",
                    "Purchase Order Item-igst",
                    "Purchase Order Item-igst_amt",
                    "Item-service_item",
                    "Purchase Invoice Item-tax_and_charges",
                    "Purchase Invoice Item-sgst",
                    "Purchase Invoice Item-sgst_amt",
                    "Purchase Invoice Item-column_break_rsqs2",
                    "Purchase Invoice Item-cgst",
                    "Purchase Invoice Item-cgst_amt",
                    "Purchase Invoice Item-column_break_ssahi",
                    "Purchase Invoice Item-igst",
                    "Purchase Invoice Item-igst_amt",
                    "Purchase Receipt Item-tax_and_charges",
                    "Purchase Receipt Item-sgst",
                    "Purchase Receipt Item-sgst_amt",
                    "Purchase Receipt Item-column_break_uiyor",
                    "Purchase Receipt Item-cgst",
                    "Purchase Receipt Item-cgst_amt",
                    "Purchase Receipt Item-column_break_o1yii",
                    "Purchase Receipt Item-igst",
                    "Purchase Receipt Item-igst_amt",
                    "Purchase Taxes and Charges-service_price",
                    "Purchase Receipt-gate_entry",
                    "Purchase Receipt Item-bags_qty",
                    "Quality Inspection Reading-bag_weight",
                    "Quality Inspection Reading-rate",
                    "Quality Inspection Reading-batch",
                    "Quality Inspection Reading-item_status",
                    "Quality Inspection Reading-location",
                    "Purchase Receipt Item-bags_qty",
                    "Purchase Receipt Item-accepted_bags_no",
                    "Sales Invoice-buyer_name",
                    "Sales Invoice-same_as_buyer",
                    "Quotation-port_address",
                    "Quotation-loading_port",
                    "Quotation-column_break_61bbb",
                    "Quotation-discharge_port",
                    "Quotation-column_break_opelv",
                    "Quotation-final_destination",
                    "Sales Order-port_address",
                    "Sales Order-loading_port",
                    "Sales Order-column_break_0vzyv",
                    "Sales Order-discharge_port",
                    "Sales Order-column_break_otvwt",
                    "Sales Order-final_destination",
                    "Sales Invoice-port_addres",
                    "Sales Invoice-loading_port",
                    "Sales Invoice-column_break_1pxii",
                    "Sales Invoice-discharge_port",
                    "Sales Invoice-column_break_3jpjz",
                    "Sales Invoice-final_destination"
                    "Sales Order-services_item",
                    "Sales Order-services_items",
                    "Sales Invoice-services_items",
                    "Sales Invoice-services_item",
                    "Quotation-services_items",
                    "Quotation-services_item",
                    "Sales Invoice-final_destination",
                    "Quotation Item-uom_factor",
                    "Quotation Item-quantity",
                    "Sales Order Item-uom_factor",
                    "Sales Order Item-quantity",
                    "Sales Order Item-area_rate",
                    "Sales Invoice Item-uom_factor",
                    "Sales Invoice Item-quantity",
                    "Sales Invoice Item-area_rate",
                    "Quotation Item-area_rate",
                    "Delivery Note Item-quantity",
                    "Packing Slip Item-quantity",
                    "Quotation Item-rate_in_usd",
                    "Sales Order Item-rate_in_usd",
                    "Sales Invoice Item-rate_in_usd",
                    "Delivery Note Item-uom_factor",
                    "Delivery Note Item-area_rate",
                    "Delivery Note Item-rate_in_usd",
                    "Packing Slip Item-crate",
                    "Packing Slip Item-crate_dimension",
                    "Customer-custom_iec_code",
                    "Sales Invoice-custom_iec_code",
                    "Sales Invoice-custom_container_no",
                    "Sales Invoice-custom_column_break_3jgtt",
                    "Sales Invoice-custom_liner_otl_no",
                    "Sales Invoice-custom_f_seal_no",
                    "Sales Invoice-custom_column_break_lhfgy",
                    "Sales Invoice-custom_bl_no",
                    "Sales Invoice-custom_sb_no",
                    "Packing Slip-no_of_slabes",
                    "Sales Invoice-custom_licence_details",
                    "Sales Invoice-custom_epcg_no",
                    "Sales Invoice-custom_column_break_af7dm",
                    "Sales Invoice-custom_dated",
                    "Sales Invoice-custom_section_break_znnfb",
                    "Sales Invoice-custom_advance_authorisation_number",
                    "Sales Invoice-custom_column_break_tuozl",
                    "Sales Invoice-custom_dt",
                    "Customer-custom_buyer_if_not_consignee",
                    "Customer-custom_section_break_eaq9b",
                    "Customer-custom_buyer_if_not_consignees",
                    "Customer-custom_address_name",
                    "Customer-custom_address_details",
                    "Customer-custom_column_break_xz3ny",
                    "Customer-custom_country",
                    "Customer-custom_tel_ph_no",
                    "Item-custom_item_color",
                    "Company-custom_iec_no",
                    "Sales Invoice-vessel_no",
                    "Customer-custom_remarks",
                    "Customer-custom_customer_id",
                    "Work Order-custom_moulding_number",
                    "Work Order-custom_semi_finished_good",
                    "Work Order-custom_moulding_date",

                    "Stock Entry Detail-fetch_serial_no",
                    "BOM-custom_item_name",
                    "Operation-custom_is_rework",
                    "Quotation-custom_is_new_customer",
                    "Serial No-custom_is_scrap",
                    "Sales Invoice-custom_igst_18",
                    "Sales Invoice-custom_gst_input_ob",
                    "Sales Invoice-custom_balance_input_tax_avlbl",
                    "Sales Invoice-custom_gst_amt_of_this_inv",
                    "Production Plan Item-custom_port_details",
                    "Production Plan Item-custom_wt_gross",
                    "Production Plan Item-custom_port_name",
                    "Material Request Plan Item-custom_total_stock_qty",
                    "Stock Entry Detail-custom_supplier",
                    "Serial No-custom_grade",
                    "Serial No-custom_remarks",
                    "Serial No-custom_column_break_xrukn",
                    "Serial No-custom_defects",
                    "Serial No-custom_weight",
                    "Serial No-custom_width",
                    "Serial No-custom_length",
                    "Serial No-custom_section_break_dfwvv",
                    "Packing Slip Item-custom_serial_no",
                    "Packing Slip Item-custom_grade",
                    "Packing Slip Item-custom_width",
                    "Packing Slip Item-custom_lenght",
                    "Packing Slip-custom_samples",
                    "Packing Slip-custom_sample_items",
                    "Packing Slip Item-custom_thickness",
                    "Packing Slip-custom_net_area_sqmt",
                    "Packing Slip Item-custom_crate_weight",
                    "Sales Person-custom_user",
                    "Stock Reconciliation-custom_supplier",
                    "Stock Entry Detail-custom_wo_qty",
                    "Stock Entry-custom_material_transfer",
                    "Purchase Receipt-custom_supplier_invoice_no",
                    "Purchase Receipt-custom_supplier_invoice_date",
                    "Item Price-custom_uom_factor",
                    "Sales Invoice Item-custom_marks_and_nos",
                    "Sales Invoice Item-custom_no_of_w__crtblbox",
                    "Sales Order Item-custom_no_of_w__crtblbox",
                    "Sales Order Item-custom_marks_and_nos",
                    "Sales Invoice-custom_fob_details",
                    "Sales Order-custom_gross_weight",
                    "Sales Order-custom_net_weight",
                    "Purchase Receipt-custom_inspection_required_before_purchase",
                    "Customer-custom_address_name_",
                    "Packing Slip Item-custom_item_description_"
                ]
            ]
        }
    },
            {
        "dt": "Role",
        "filters": [
            [
                "name",
                "in",
                [
                    "Purchase Head",
                    "Store Head",
                    "Quality Head",
                    "Admin",
                    "Request Dept Head",
                    "Molding Head",
                    "R&D Head",
                    "Molding Dept",
                    "Materail Request Head"
                ]
            ]
        ]
    },
            {
        "dt": "Custom DocPerm",
        "filters": [
            [
                "name",
                "in",
                [
                    "8322dfbb0b",
                    "9684676885",
                    "c318e405c5",
                    "9237e91849",
                    "6ed315a639",
                    "bc778fc90b",
                    "c0048fe021",
                    "51b75e3f37",
                    "26293b4438",
                    "50a1752e8c",
                    "db3eaabc48",
                    "fe009e4bc0"
                ]
            ]
        ]
    },
            {
        "dt": "Workflow",
        "filters": [
            [
                "name",
                "in",
                [
                    "Purchase Order"
                ]
            ]
        ]
    },
            {
        "dt": "Workflow State",
        "filters": [
            [
                "name",
                "in",
                [
                    "Created"
                ]
            ]
        ]
    },
    {
        "dt": "Translation",
        "filters": [
            [
                "name",
                "in",
                [
                    "87fcfdc3de",
                    "dee81dfb3c"
                ]
            ]
        ]
    },
    {
        "dt": "Property Setter",
        "filters": [
            [
                "name",
                "in",
                [
                    "Serial No-batch_no-read_only",
                    "Purchase Taxes and Charges-rate-in_list_view",
                    "Purchase Order Item-amount-label",
                    "Quality Inspection Reading-item_status",
                    "Quality Inspection Reading-specification-label",
                    "Quality Inspection Reading-reading_value-label",
                    "Quality Inspection Reading-numeric-in_list_view",
                    "Quality Inspection-quality_inspection_template-hidden",
                    "Quality Inspection Reading-status-label",
                    "Quality Inspection Reading-status-in_list_view",
                    "Purchase Receipt-main-default_print_format",
                    "Quality Inspection Reading-specification-columns",
                    "Sales Order Item-item_code-columns",
                    "Sales Order Item-delivery_date-columns",
                    "Quotation Item-rate-columns",
                    "Quotation Item-amount-columns",    
                    "Sales Order Item-item_code-columns",
                    "Sales Order Item-delivery_date-in_list_view",
                    "Sales Order Item-warehouse-in_list_view",
                    "Sales Order Item-rate-columns",
                    "Sales Order Item-amount-columns",
                    "Sales Invoice Item-item_code-columns",
                    "Sales Invoice Item-qty-columns",
                    "Sales Invoice Item-rate-columns",
                    "Sales Invoice Item-amount-columns",
                    "Delivery Note Item-qty-columns",
                    "Delivery Note Item-uom-columns",
                    "Packing Slip Item-item_name-in_list_view",
                    "Packing Slip Item-qty-columns",
                    "Delivery Note Item-uom-in_list_view",
                    "Delivery Note Item-item_code-columns",
                    "Delivery Note Item-rate-columns",
                    "Delivery Note Item-base_amount-in_list_view",
                    "Delivery Note Item-base_amount-columns",
                    "Delivery Note Item-amount-columns",
                    "Sales Invoice-transporter_info-hidden",
                    "Sales Invoice-transporter_info-collapsible_depends_on",
                    "Sales Invoice-vehicle_no-hidden",
                    "Sales Invoice-main-field_order",
                    "Customer-main-field_order",
                    "Sales Invoice-naming_series-options",
                    "Customer-customer_name-in_global_search",
                    "Customer-customer_name-no_copy",
                    "Customer-naming_series-reqd",
                    "Customer-main-naming_rule",
                    "Customer-main-autoname",
                    "Opportunity-items_section-hidden",
                    "Sales Order-place_of_supply-hidden",
                    "Production Plan Item-bom_no-columns",
                    "Production Plan Item-planned_qty-columns",
                    "Material Request Plan Item-quantity-columns",
                    "Material Request Plan Item-required_bom_qty-columns",
                    "Stock Entry Detail-basic_rate-columns",
                    "Stock Entry Detail-s_warehouse-columns",
                    "Stock Entry Detail-batch_no-columns",
                    "Stock Entry Detail-batch_no-in_list_view",
                    "Stock Entry Detail-qty-columns",
                    "Quotation-currency_and_price_list-collapsible",
                    "Sales Order-currency_and_price_list-collapsible",
                    "Sales Invoice-currency_and_price_list-collapsible",
                    "Packing Slip Item-batch_no-read_only",
                    "Packing Slip Item-item_code-read_only",
                    "Packing Slip Item-qty-read_only",
                    "Delivery Note-lr_no-label",
                    "Quotation-customer_address-reqd",
                    "Quotation-shipping_address_name-reqd",
                    "Sales Order-customer_address-reqd",
                    "Sales Order-shipping_address_name-reqd",
                    "Delivery Note-customer_address-reqd",
                    "Delivery Note-shipping_address_name-reqd",
                    "Sales Invoice-lr_no-hidden",
                    "Sales Invoice-lr_no-label"
                ]
            ]
        ]
    },
        {
        "dt": "Defects",
        "filters": [
            [
                "name",
                "in",
                [
                    "BOW",
                    "Thickness",
                    "Variation",
                    "Porocity",
                    "Paper deep"
                ]
            ]
        ]
    },
    {
        "dt": "Print Format",
        "filters": [
            [
                "name",
                "in",
                [
                    "Sales Invoice Without GST (Customer Side)",
                    "Sales Invoice Without GST(Without customer info.)",
                    "Sales Invoice With GST(Without customer info.)",
                    "Sales Invoice With GST (Customer Side)",
                    "Packing Slip"
                ]
            ]
        ]
    },
    {
        "dt": "Incoterm",
        "filters": [
            [
                "name",
                "in",
                [
                    "C&I",
                    "XoX",
                    "CIF",
                    "C&F",
                    "FOB"
                ]
            ]
        ]
    }
]
    
