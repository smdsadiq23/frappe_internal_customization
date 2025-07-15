# customization_app/customization_app/utils.py

import frappe

def on_employee_update(doc, method):
    """
    When Employee status changes to 'Left', disable linked User
    """
    if doc.status == "Left" and doc.user_id:
        user = frappe.get_doc("User", doc.user_id)
        user.enabled = 0  # Disable the user
        user.save(ignore_permissions=True)
        frappe.db.commit()
        frappe.msgprint(f"User {user.name} has been disabled because Employee status is now 'Left'")


def before_naming_employee(doc, method):
    if doc.country_code:
        doc.country_code = doc.country_code.upper()    