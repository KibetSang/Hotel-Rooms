
import frappe
from frappe.utils import nowdate, flt


def _get_settings():
    return frappe.get_single("Hotel Settings")


def create_sales_invoice_for_booking(booking_doc):
    """Create & submit ERPNext Sales Invoice from Booking."""
    settings = _get_settings()
    if not settings.company:
        frappe.throw("Set Company in Hotel Settings.")
    customer = booking_doc.customer
    if not customer:
        frappe.throw("Booking must have a Customer.")

    items = []

    # Room charge line
    room_income_account = settings.room_income_account
    description = f"Room {booking_doc.room} - {booking_doc.nights} nights @ {booking_doc.room_rate}"
    items.append({
        "item_code": None,
        "item_name": "Room Accommodation",
        "description": description,
        "qty": 1,
        "rate": flt(booking_doc.total_room_amount),
        "income_account": room_income_account,
    })

    # Add-on services
    for it in booking_doc.get("addon_items") or []:
        srv = frappe.get_doc("Addon Service", it.service)
        items.append({
            "item_code": srv.erpnext_item if getattr(srv, 'erpnext_item', None) else None,
            "item_name": srv.service_name,
            "description": srv.service_name,
            "qty": flt(it.qty),
            "rate": flt(it.rate),
            "income_account": srv.income_account or settings.addon_income_account,
        })

    inv = frappe.get_doc({
        "doctype": "Sales Invoice",
        "company": settings.company,
        "customer": customer,
        "posting_date": booking_doc.posting_date or nowdate(),
        "currency": settings.currency,
        "items": items,
    })

    if settings.tax_template:
        inv.taxes_and_charges = settings.tax_template

    inv.insert()
    inv.submit()

    return inv.name


def post_internal_gl_for_booking(booking_doc):
    """Post double-entry to internal ledger: Debit Receivable, Credit Revenues."""
    settings = _get_settings()
    total = flt(booking_doc.grand_total)
    if total <= 0:
        return

    # Debit Accounts Receivable
    frappe.get_doc({
        "doctype": "Hotel GL Entry",
        "posting_date": booking_doc.posting_date,
        "account": settings.receivable_account or "Accounts Receivable",
        "debit": total,
        "credit": 0,
        "voucher_type": "Booking",
        "voucher_no": booking_doc.name,
        "remarks": f"Receivable for {booking_doc.customer}",
    }).insert()

    # Credit Room Revenue
    if flt(booking_doc.total_room_amount) > 0:
        frappe.get_doc({
            "doctype": "Hotel GL Entry",
            "posting_date": booking_doc.posting_date,
            "account": "Room Revenue",
            "debit": 0,
            "credit": flt(booking_doc.total_room_amount),
            "voucher_type": "Booking",
            "voucher_no": booking_doc.name,
            "remarks": f"Room revenue for {booking_doc.room}",
        }).insert()

    # Credit Addon Revenue
    if flt(booking_doc.total_addon_amount) > 0:
        frappe.get_doc({
            "doctype": "Hotel GL Entry",
            "posting_date": booking_doc.posting_date,
            "account": "Addon Revenue",
            "debit": 0,
            "credit": flt(booking_doc.total_addon_amount),
            "voucher_type": "Booking",
            "voucher_no": booking_doc.name,
            "remarks": "Add-on revenue",
        }).insert()
