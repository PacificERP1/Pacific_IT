import frappe

# permission query for the Lead doctype
def get_permission_query_conditions_for_lead_list(user):
    if not user:
        user = frappe.session.user
    if "System Manager" and "Admin" in frappe.get_roles(user):
        return None
    if "Sales User" in frappe.get_roles(user):
        sales_user=frappe.get_doc("Sales Person",{"custom_user":frappe.session.user})
        all_data=get_sales_hierarchy(sales_user.name)
        if len(all_data) > 1:
            return """`tabLead`.owner IN  {list}""".format(list=tuple(all_data))
        else:
            return """`tabLead`.owner = '{list}' """.format(list=all_data[0])
        

# permission query for the Customer doctype
def get_permission_query_conditions_for_customer_list(user):
    if not user:
        user = frappe.session.user
    if "System Manager" and "Admin" in frappe.get_roles(user):
        return None
    if "Sales User" in frappe.get_roles(user):
        sales_user=frappe.get_doc("Sales Person",{"custom_user":frappe.session.user})
        all_data=get_sales_hierarchy(sales_user.name)
        if len(all_data) > 1:
            return """`tabCustomer`.owner IN  {list}""".format(list=tuple(all_data))
        else:
            return """`tabCustomer`.owner = '{list}' """.format(list=all_data[0]) 



# permission query for the Opportunity doctype
def get_permission_query_conditions_for_opportunity_list(user):
    if not user:
        user = frappe.session.user
    if "System Manager" and "Admin" in frappe.get_roles(user):
        return None
    if "Sales User" in frappe.get_roles(user):
        sales_user=frappe.get_doc("Sales Person",{"custom_user":frappe.session.user})
        all_data=get_sales_hierarchy(sales_user.name)
        if len(all_data) > 1:
            return """`tabOpportunity`.owner IN  {list}""".format(list=tuple(all_data))
        else:
            return """`tabOpportunity`.owner = '{list}' """.format(list=all_data[0])


# permission query for the Quotation doctype
def get_permission_query_conditions_for_quotation_list(user):
    if not user:
        user = frappe.session.user
    if "System Manager" and "Admin" in frappe.get_roles(user):
        return None
    if "Sales User" in frappe.get_roles(user):
        sales_user=frappe.get_doc("Sales Person",{"custom_user":frappe.session.user})
        all_data=get_sales_hierarchy(sales_user.name)
        if len(all_data) > 1:
            return """`tabQuotation`.owner IN  {list}""".format(list=tuple(all_data))
        else:
            return """`tabQuotation`.owner = '{list}' """.format(list=all_data[0])


# permission query for the Sales Order doctype
def get_permission_query_conditions_for_sales_order_list(user):
    if not user:
        user = frappe.session.user
    if "System Manager" and "Admin" in frappe.get_roles(user):
        return None
    if "Sales User" in frappe.get_roles(user):
        sales_user=frappe.get_doc("Sales Person",{"custom_user":frappe.session.user})
        all_data=get_sales_hierarchy(sales_user.name)
        if len(all_data) > 1:
            return """`tabSales Order`.owner IN  {list}""".format(list=tuple(all_data))
        else:
            return """`tabSales Order`.owner = '{list}' """.format(list=all_data[0])

# permission query for the Contact doctype
def get_permission_query_conditions_for_contact_list(user):
    if not user:
        user = frappe.session.user
    if "System Manager" and "Admin" in frappe.get_roles(user):
        return None
    if "Sales User" in frappe.get_roles(user):
        sales_user=frappe.get_doc("Sales Person",{"custom_user":frappe.session.user})
        all_data=get_sales_hierarchy(sales_user.name)
        if len(all_data) > 1:
            return """`tabContact`.owner IN  {list}""".format(list=tuple(all_data))
        else:
            return """`tabContact`.owner = '{list}' """.format(list=all_data[0])

# permission query for the Address doctype
def get_permission_query_conditions_for_address_list(user):
    if not user:
        user = frappe.session.user
    if "System Manager" and "Admin" in frappe.get_roles(user):
        return None
    if "Sales User" in frappe.get_roles(user):
        sales_user=frappe.get_doc("Sales Person",{"custom_user":frappe.session.user})
        all_data=get_sales_hierarchy(sales_user.name)
        if len(all_data) > 1:
            return """`tabAddress`.owner IN  {list}""".format(list=tuple(all_data))
        else:
            return """`tabAddress`.owner = '{list}' """.format(list=all_data[0])

# permission query for the Sales Person doctype
def get_permission_query_conditions_for_sales_person_list(user):
    if not user:
        user = frappe.session.user
    if "System Manager" and "Admin" in frappe.get_roles(user):
        return None
    if "Sales User" in frappe.get_roles(user):
        sales_user=frappe.get_doc("Sales Person",{"custom_user":frappe.session.user})
        all_data=get_sales_hierarchy(sales_user.name)
        if len(all_data) > 1:
            return """`tabSales Person`.custom_user IN  {list}""".format(list=tuple(all_data))
        else:
            return """`tabSales Person`.custom_user = '{list}' """.format(list=all_data[0])                        
        

def get_sales_hierarchy(user_id):
    sales_hierarchy = []

    # Function to recursively traverse the sales hierarchy
    def traverse_sales_hierarchy(user_id):
        sales_person = frappe.get_doc("Sales Person", user_id)
        if sales_person:
            sales_hierarchy.append(sales_person.custom_user)

            subordinates = frappe.get_all("Sales Person", filters={"parent_sales_person": user_id}, fields=["name"])
            for subordinate in subordinates:
                traverse_sales_hierarchy(subordinate["name"])

    traverse_sales_hierarchy(user_id)

    return sales_hierarchy


