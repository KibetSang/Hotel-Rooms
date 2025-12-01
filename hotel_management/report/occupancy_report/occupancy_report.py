
import frappe

def execute(filters=None):
    filters = filters or {}
    date_from = filters.get("date_from")
    date_to = filters.get("date_to")

    data = frappe.db.sql(
        """
        SELECT room, status, check_in, check_out
        FROM `tabBooking`
        WHERE (%(df)s IS NULL OR check_in >= %(df)s)
          AND (%(dt)s IS NULL OR check_out <= %(dt)s)
        """,
        {"df": date_from, "dt": date_to},
        as_dict=True,
    )

    rooms_total = frappe.db.count("Room")
    occupied = sum(1 for d in data if d["status"] in ("Confirmed", "Checked In"))
    occupancy_rate = round((occupied / rooms_total) * 100, 2) if rooms_total else 0

    columns = [
        {"label": "Room", "fieldname": "room", "fieldtype": "Link", "options": "Room", "width": 120},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 120},
        {"label": "Check In", "fieldname": "check_in", "fieldtype": "Datetime", "width": 160},
        {"label": "Check Out", "fieldname": "check_out", "fieldtype": "Datetime", "width": 160},
    ]

    summary = [
        {"label": "Rooms", "value": rooms_total, "indicator": "blue"},
        {"label": "Occupied (in range)", "value": occupied, "indicator": "orange"},
        {"label": "Occupancy Rate (%)", "value": occupancy_rate, "indicator": "green"},
    ]

    return columns, data, None, summary
