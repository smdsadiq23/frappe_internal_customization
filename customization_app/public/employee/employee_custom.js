frappe.ui.form.on('Employee', {
    onload: function(frm) {
        const allowed_roles = ['HR Manager', 'HR User', 'System Manager'];
        const has_access = frappe.user_roles.some(role => allowed_roles.includes(role));

        if (!has_access) {
            frm.set_df_property('ctc', 'hidden', 1);
            frm.set_df_property('salary_currency', 'hidden', 1);
        }
    }
});