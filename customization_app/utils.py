# customization_app/customization_app/utils.py

def before_naming_employee(doc, method):
    if doc.custom_country_code:
        doc.custom_country_code = doc.custom_country_code.upper()


