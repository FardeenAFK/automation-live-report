"""Open this automation on a local screen:  python3 app.py"""
from ui import serve

serve('Live report', 'Pulls projects, timesheets and invoices into one page, so nobody builds the weekly report by hand.', ['Read three exports', 'Merge and check them', 'Build the report page'])
