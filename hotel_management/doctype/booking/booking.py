
import frappe
from frappe.model.document import Document
from frappe.utils import flt, getdate, nowdate

from hotel_management.utils.accounting import (
    create_sales_invoice_for_booking,
    post_internal_gl_for_booking,
)

class Booking(Document):
    def validate(self):
        self.compute_nights_and_amounts()
        self.validate_room_availability()

    def before_submit(self):
        # Reserve room on submit if status is Confirmed
        if self.status in ("Draft", "Confirmed"):
            self.status = "Confirmed"
            self.update_room_status("Reserved")

    def on_cancel(self):
        # Free room
        self.update_room_status("Available")

    def compute_nights_and_amounts(self):
        if self.check_in and self.check_out:
            ci = getdate(self.check_in)
            co = getdate(self.check_out)
            if co <= ci:
                frappe.throw("Check-out must be after check-in.")
            self.nights = (co - ci).days
        # Room rate: override > room.rate > room_type.base_rate
        room = frappe.get_doc("Room", self.room)
        rate = flt(self.room_rate) or flt(room.rate)
        if not rate:
            rt = frappe.get_doc("Room Type", room.room_type)
            rate = flt(rt.base_rate)
        self.room_rate = rate
        self.total_room_amount = flt(self.nights) * flt(self.room_rate)
        # Add-ons
        total_addons = 0.0
        for it in self.get("addon_items") or []:
            if not it.rate:
                srv = frappe.get_doc("Addon Service", it.service)
                it.rate = flt(srv.price)
            it.amount = flt(it.qty) * flt(it.rate)
            total_addons += flt(it.amount)
        self.total_addon_amount = total_addons
        self.grand_total = flt(self.total_room_amount) + flt(self.total_addon_amount)
        if not self.posting_date:
            self.posting_date = nowdate()

    def validate_room_availability(self):
        # Overlap check for Confirmed or Checked In bookings
        overlap = frappe.db.sql(
            """
            SELECT name FROM `tabBooking`
            WHERE room=%s AND name!=%s AND status IN ('Confirmed','Checked In')
              AND ((%s BETWEEN check_in AND check_out) OR (%s BETWEEN check_in AND check_out)
              OR (check_in BETWEEN %s AND %s))
            """,
            (self.room, self.name or "New Booking", self.check_in, self.check_out, self.check_in, self.check_out),
        )
        if overlap:
            frappe.throw("Room is not available in the selected period.")

    def update_room_status(self, new_status):
        frappe.db.set_value("Room", self.room, "status", new_status)

    @frappe.whitelist()
    def check_in_guest(self):
        if self.status not in ("Confirmed", "Draft"):
            frappe.throw("Booking must be Confirmed to check in.")
        self.status = "Checked In"
        self.update_room_status("Occupied")
        self.save()
        return {"message": "Guest checked in."}

    @frappe.whitelist()
    def check_out_guest(self):
        if self.status != "Checked In":
            frappe.throw("Only Checked In bookings can be checked out.")
        self.compute_nights_and_amounts()
        settings = frappe.get_single("Hotel Settings")
        # Post revenue (ERPNext or internal ledger)
        if settings.erpnext_integration:
            inv_name = create_sales_invoice_for_booking(self)
            self.folio_invoice = inv_name
        else:
            post_internal_gl_for_booking(self)
        # Free room
        self.update_room_status("Available")
        self.status = "Checked Out"
        self.save()
        return {"message": "Guest checked out and revenue posted."}

    @staticmethod
    def get_dashboard_data():
        return {
            "heatmap": False,
            "fieldname": "name",
            "transactions": [
                {"label": "Accounting", "items": ["Sales Invoice", "Hotel GL Entry"]}
            ],
        }
