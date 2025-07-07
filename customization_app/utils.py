# customization_app/customization_app/utils.py

def before_naming_employee(doc, method):
    if doc.country_code:
        doc.country_code = doc.country_code.upper()


