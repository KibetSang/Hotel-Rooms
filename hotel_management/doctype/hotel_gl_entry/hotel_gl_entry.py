
import frappe
from frappe.model.document import Document

class HotelGLEntry(Document):
    def validate(self):
        if not (self.debit or self.credit):
            frappe.throw("Either debit or credit must be > 0")
