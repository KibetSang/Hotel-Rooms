
import frappe
from frappe.utils import flt


def execute(filters=None):
    filters = filters or {}
    date_from = filters.get("date_from")
    date_to = filters.get("date_to")

    rows = frappe.db.sql(
        """
        SELECT name, customer, posting_date,
               total_room_amount, total_addon_amount, grand_total, folio_invoice
        FROM `tabBooking`
        WHERE (%(df)s IS NULL OR posting_date >= %(df)s)
          AND (%(dt)s IS NULL OR posting_date <= %(dt)s)
          AND status='Checked Out'
        ORDER BY posting_date ASC
        """,
        {"df": date_from, "dt": date_to},
        as_dict=True,
    )

    columns = [
        {"label": "Booking", "fieldname": "name", "fieldtype": "Link", "options": "Booking", "width": 140},
        {"label": "Customer", "fieldname": "customer", "fieldtype": "Data", "width": 180},
        {"label": "Date", "fieldname": "posting_date", "fieldtype": "Date", "width": 120},
        {"label": "Room Revenue", "fieldname": "total_room_amount", "fieldtype": "Currency", "width": 140},
        {"label": "Addon Revenue", "fieldname": "total_addon_amount", "fieldtype": "Currency", "width": 140},
        {"label": "Total", "fieldname": "grand_total", "fieldtype": "Currency", "width": 140},
        {"label": "Invoice", "fieldname": "folio_invoice", "fieldtype": "Link", "options": "Sales Invoice", "width": 160},
    ]

    total_room = sum(flt(r.total_room_amount) for r in rows)
    total_addon = sum(flt(r.total_addon_amount) for r in rows)
    total = sum(flt(r.grand_total) for r in rows)

    summary = [
        {"label": "Room Revenue", "value": total_room, "indicator": "green"},
        {"label": "Addon Revenue", "value": total_addon, "indicator": "green"},
        {"label": "Grand Total", "value": total, "indicator": "blue"},
    ]

    return columns, rows, None, summary
