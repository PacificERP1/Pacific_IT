from frappe import _

def get_data(data):
	return {
		"fieldname": "prevdoc_docname",
		"non_standard_fieldnames": {
			"Auto Repeat": "reference_document",
		},
		"transactions": [
			{"label": _("Sales Order"), "items": ["Sales Order","Proforma Invoice"]},
			{"label": _("Subscription"), "items": ["Auto Repeat"]},
		],
	}
