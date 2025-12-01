
frappe.ui.form.on('Booking', {
  refresh(frm) {
    if (frm.doc.status === 'Confirmed' || frm.doc.status === 'Draft') {
      frm.add_custom_button('Check In', () => {
        frm.call('check_in_guest').then(() => frm.reload_doc());
      }, 'Actions');
    }
    if (frm.doc.status === 'Checked In') {
      frm.add_custom_button('Check Out', () => {
        frm.call('check_out_guest').then(() => frm.reload_doc());
      }, 'Actions');
    }
  }
});
