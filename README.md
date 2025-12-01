
# Hotel Management (Frappe App)

A full-featured Hotel Rooms Management app for Frappe (v14–v15) with:

- Room & Room Type management
- Add-on Services catalog
- Booking lifecycle: reserve → check-in → check-out
- Automatic revenue posting to GL on checkout
  - If ERPNext is installed: creates & submits Sales Invoice (GL posted by ERPNext)
  - If not: uses internal **Hotel GL Entry** double-entry ledger
- Occupancy & Revenue script reports
- Workspace dashboard with shortcuts

## Quick Install

```bash
# On your bench directory
bench get-app https://github.com/<your-org>/hotel_management
bench --site yoursite.local install-app hotel_management
bench --site yoursite.local migrate
bench build
```

## Setup
1. Create Roles: Hotel Manager, Front Desk, Housekeeping, Accounts.
2. Use Role Permission Manager to grant access as needed.
3. Open **Hotel Settings** to configure:
   - Company, Currency
   - ERPNext integration (optional)
   - Income Accounts (Room, Addon) & Receivable (internal ledger)
   - Sales Taxes and Charges Template (ERPNext only)

## Workflow
1. Create **Room Types** and **Rooms**.
2. Define **Add-on Services** (laundry, meals, spa, etc.).
3. Create & Submit **Booking** → status "Confirmed" and room becomes "Reserved".
4. **Check In** → Booking: "Checked In", Room: "Occupied".
5. **Check Out** → totals computed; posting to GL (ERPNext or internal ledger). Booking: "Checked Out", Room: "Available".
6. Use **Occupancy Report** and **Revenue Report** for analytics.

## License
MIT
