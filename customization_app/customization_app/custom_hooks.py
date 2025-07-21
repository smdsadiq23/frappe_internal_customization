# customization_app/custom_hooks.py
 
import frappe
 
def task_on_update(doc, method):

    # Only trigger if status or assignee has changed

    if doc.has_value_changed("status") or doc.has_value_changed("custom_assigned_to"):

        send_assignment_notification(doc)
 

def send_assignment_notification(doc):

    # Get system/site URL

    site_url = frappe.utils.get_url()

    task_url = f"{site_url}/app/task/{doc.name}"
 
    # Compose email subject

    email_subject = f"Task '{doc.name}' Updated: Status or Assignee Changed"
 
    # Build HTML message body

    message = f"""
<p>The task <strong>{doc.name}</strong> has been updated.</p>
 
    <ul>
<li><strong>Subject:</strong> {doc.subject or 'N/A'}</li>
<li><strong>Status:</strong> {doc.status or 'N/A'}</li>
<li><strong>Assigned To:</strong> {doc.custom_assigned_to or 'Unassigned'}</li>
</ul>
 
    <p>
<a href="{task_url}" target="_blank" style="color:#007bff; text-decoration:underline;">

            🔗 View Task in ERPNext
</a>
</p>
 
    <p>This notification was sent to inform you of recent changes.</p>

    """
 
    # Determine recipients

    recipients = []
 
    if doc.custom_created_by:

        recipients.append(doc.custom_created_by)

    if doc.custom_assigned_to:

        recipients.append(doc.custom_assigned_to)
 
    # Remove duplicates (in case created_by == assigned_to)
    recipients = list(set(recipients))
 
    # Log for debugging
    frappe.log_error(f"📬 Recipients: {', '.join(recipients)}", "Task Update Notification")

    print(recipients)
 
    if recipients:

        try:

            frappe.sendmail(

                recipients=recipients,

                subject=email_subject,

                message=message,

                header=["Task Update Notification", "orange"],

                delayed=False  # For testing; set to True in production

            )

            frappe.log_error(f"✅ Sent email to: {', '.join(recipients)}", "Task Update Notification")

        except Exception as e:

            frappe.log_error(f"❌ Failed to send email. Error: {str(e)}", "Task Update Notification")


    for recipient in recipients:
        try:
            frappe.sendmail(
                recipients=[recipient],  # Only one email at a time
                subject=email_subject,
                message=message,
                header=["Task Update Notification", "orange"],
                delayed=False
            )
            frappe.log_error(f"✅ Sent email to: {recipient}", "Task Update Notification")
        except Exception as e:
            frappe.log_error(f"❌ Failed to send email to {recipient}. Error: {str(e)}", "Task Update Notification")
 
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

def send_offer_letter_email(doc, method=None):
    # 1. Resolve the attachment (unchanged)
    file_url = doc.custom_offer_letter
    if not file_url:
        return
    file_doc = frappe.get_doc("File", {"file_url": file_url})
    attachment = {
        "fname": file_doc.file_name,
        "fcontent": file_doc.get_content()
    }

    # 2. Get the applicant’s e-mail from Job Applicant
    applicant_email = None
    if doc.job_applicant:
        applicant_email = frappe.db.get_value(
            "Job Applicant",
            doc.job_applicant,             # name of the linked record
            "email_id"                     # field to fetch
        )

    if not applicant_email:
        frappe.log_error(
            title="Job Offer hook: no email",
            message=f"Could not find email_id for Job Applicant {doc.job_applicant}"
        )
        return

    # 3. Send the mail
    frappe.sendmail(
        recipients=[applicant_email],       # ← now comes from Job Applicant
        subject=f"Job Offer – {doc.name}",
        message=f"""
            <p>Dear {doc.applicant_name},</p>
            <p>I hope this message finds you well.</p>
            <p>We are pleased to share the official Offer Letter for the position of {doc.designation} at {doc.company}. Please find the attached document for your review, which outlines the terms of your employment including role details, compensation, and other relevant information.</p>
            <p>Kindly take the time to go through the offer, and feel free to reach out if you have any questions or need further clarification.</p>
            <p>We’re excited about the possibility of you joining our team and look forward to your response.</p>
        """,
        attachments=[attachment],
        reference_doctype=doc.doctype,
        reference_name=doc.name,
        add_unsubscribe_link=False
    )