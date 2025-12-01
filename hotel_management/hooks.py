
app_name = "hotel_management"
app_title = "Hotel Management"
app_publisher = "Your Company"
app_description = "Hotel Rooms, Addon Services, Booking, GL & Reports"
app_email = "support@example.com"
app_license = "MIT"

# Workspaces and assets
app_include_js = []
app_include_css = []

# Doctype events

doc_events = {
    "Booking": {
        "before_submit": "hotel_management.doctype.booking.booking.before_submit",
        "on_cancel": "hotel_management.doctype.booking.booking.on_cancel",
    }
}

scheduler_events = {
    "daily": [
        # "hotel_management.utils.jobs.auto_release_no_show",
    ]
}
