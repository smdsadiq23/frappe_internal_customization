# customization_app/customization_app/utils.py


import frappe
from frappe import _

def create_user_before_employee(doc, method):
    """
    Called on Employee before_insert
    Creates User first, so role won't be removed
    """
    if doc.user_id:
        return  # Already linked

    email = doc.company_email.strip().lower() if doc.company_email else None
    if not email:
        frappe.throw(_("Company Email is required to create a User"))

    # 👉 Create User first (before Employee is inserted)
    if not frappe.db.exists("User", email):
        try:
            user = frappe.get_doc({
                "doctype": "User",
                "first_name": doc.employee_name or doc.first_name,
                "last_name": doc.last_name,
                "email": email,
                "gender": doc.gender,
                "send_welcome_email": 1,
                "user_type": "System User",
                "roles": [{"role": "Projects User"}]
            })
            user.flags.ignore_permissions = True
            user.insert()
        except Exception as e:
            frappe.log_error(f"User creation failed for {email}: {str(e)}")
            frappe.throw(_("Failed to create User: {0}").format(str(e)))

    # ✅ Set user_id BEFORE Employee is inserted
    doc.user_id = email


def ensure_employee_role(doc, method):
    """
    Re-adds 'Employee' role if removed by background job
    Runs on Employee on_update (after User is saved)
    """
    if not doc.user_id:
        return

    # Check if User exists and has "Employee" role
    if frappe.db.exists("User", doc.user_id):
        user = frappe.get_doc("User", doc.user_id)
        has_employee_role = any(r.role == "Employee" for r in user.roles)

        if not has_employee_role:
            user.add_roles("Employee")
            frappe.msgprint(
                _("Employee role re-added for {0}").format(doc.user_id),
                alert=True,
                indicator="green"
            )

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