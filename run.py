"""Live report: pulls projects, timesheets and invoices into one page, so nobody builds the weekly report by hand.

Run:  python3 run.py            (reads the three sample CSV exports, writes out/report.html)
      python3 run.py --watch    (rebuilds whenever one of the files changes)
"""
import csv, html, os, sys, time
from collections import defaultdict
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.environ.get("AFK_INPUT") or os.path.join(HERE, "sample")      # app.py points this at its own working copy
S, OUT = IN, (os.environ.get("AFK_OUT") or os.path.join(HERE, "out"))
FILES = [os.path.join(S, n) for n in ("projects.csv", "timesheets.csv", "invoices.csv")]
RATE = 85                                              # cost of one hour, used for the margin column


def read(path):
    return list(csv.DictReader(open(path, newline="", encoding="utf-8")))


def build():
    key = lambda s: " ".join(s.lower().split())
    projects, dupes = {}, []
    for p in read(FILES[0]):                           # the same project typed twice with different capitals is one project
        k = key(p["project"])
        if k in projects:
            dupes.append(p["project"])
        else:
            projects[k] = p
    hours, billed, unpaid = defaultdict(float), defaultdict(float), defaultdict(float)
    for t in read(FILES[1]):
        hours[key(t["project"])] += float(t["hours"])
    for i in read(FILES[2]):
        billed[key(i["project"])] += float(i["amount"])
        if i["paid"] != "yes":
            unpaid[key(i["project"])] += float(i["amount"])
    rows, flags = "", []
    for k, p in projects.items():
        used, budget = hours[k], float(p["budget_hours"])
        margin = billed[k] - used * RATE
        over = used > budget
        if over:
            flags.append(f"{p['project']} is {used - budget:.0f} hours over budget")
        if unpaid[k]:
            flags.append(f"{p['project']} has {unpaid[k]:,.0f} unpaid")
        rows += (f"<tr><td>{html.escape(p['project'])}</td><td>{html.escape(p['client'])}</td><td>{html.escape(p['owner'])}</td>"
                 f"<td class='{'bad' if over else ''}'>{used:.0f} / {budget:.0f}</td><td>{billed[k]:,.0f}</td>"
                 f"<td class='{'bad' if unpaid[k] else ''}'>{unpaid[k]:,.0f}</td><td class='{'bad' if margin < 0 else ''}'>{margin:,.0f}</td></tr>")
    notes = "".join(f"<li>{html.escape(x)}</li>" for x in flags + [f"Merged a duplicate entry: {d}" for d in dupes]) or "<li>Nothing needs attention.</li>"
    page = ("<!doctype html><meta charset='utf-8'><title>Studio report</title><style>body{font:15px system-ui;max-width:900px;margin:40px auto}"
            "table{width:100%;border-collapse:collapse}td,th{padding:8px;border-bottom:1px solid #ddd;text-align:left}.bad{color:#c0392b;font-weight:600}</style>"
            f"<h1>Studio report</h1><p>Updated {datetime.now():%Y-%m-%d %H:%M}. Built from three exports, no manual steps.</p>"
            f"<h2>Needs attention</h2><ul>{notes}</ul><h2>Projects</h2><table><tr><th>Project</th><th>Client</th><th>Owner</th>"
            f"<th>Hours used / budget</th><th>Billed</th><th>Unpaid</th><th>Margin</th></tr>{rows}</table>")
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "report.html"), "w", encoding="utf-8").write(page)
    print(f"Report rebuilt: {len(projects)} projects, {len(flags)} things flagged, {len(dupes)} duplicate merged. Open {os.path.join(OUT, 'report.html')}")


def main():
    build()
    if "--watch" in sys.argv:
        seen = [os.path.getmtime(f) for f in FILES]
        while True:
            time.sleep(1)
            now = [os.path.getmtime(f) for f in FILES]
            if now != seen:
                seen = now
                build()


if __name__ == "__main__":
    main()
