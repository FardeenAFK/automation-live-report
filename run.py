"""Live report: pulls projects, timesheets and invoices into one page, so nobody builds the weekly report by hand.

Run:  python3 run.py            (reads the three sample CSV exports, writes out/report.html)
      python3 run.py --watch    (rebuilds whenever one of the files changes)

Anything that does not add up is listed at the top of the page under "Needs attention": projects over budget, unpaid
invoices, hours or invoices for a project that is not in the project list, and rows that could not be read.
"""
import html, os, sys, time
from collections import defaultdict
from datetime import datetime

from common import IN, OUT, number, one_line, read_rows, write, yes

FILES = [os.path.join(IN, n) for n in ("projects.csv", "timesheets.csv", "invoices.csv")]
RATE = 85                                              # cost of one hour, used for the margin column


def hrs(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")          # 20 -> "20", 0.4 -> "0.4"


def build():
    key = lambda s: " ".join(one_line(s).lower().split())
    projects, flags = {}, []
    for n, p in enumerate(read_rows(FILES[0]), 2):       # the same project typed twice with different capitals is one project
        k = key(p.get("project"))
        try:
            if not k:
                raise ValueError("no project name")
            budget = number(p.get("budget_hours"), "budget")
            if k in projects:
                same = projects[k]["budget"] == budget
                flags.append(f"{p['project']} is listed twice" + ("; the duplicate was merged" if same else f" with different budgets; kept {hrs(projects[k]['budget'])} hours"))
            else:
                projects[k] = dict(p, budget=budget)
        except ValueError as e:
            flags.append(f"projects.csv row {n} was skipped: {e}")
    hours, billed, unpaid = defaultdict(float), defaultdict(float), defaultdict(float)
    lost_h, lost_m = defaultdict(float), defaultdict(float)
    for n, t in enumerate(read_rows(FILES[1]), 2):
        try:
            k, h = key(t.get("project")), number(t.get("hours"), "hours")
            (hours if k in projects else lost_h)[k if k in projects else one_line(t.get("project")) or "(no project)"] += h
        except ValueError as e:
            flags.append(f"timesheets.csv row {n} was skipped: {e}")
    for n, i in enumerate(read_rows(FILES[2]), 2):
        try:
            k, amt = key(i.get("project")), number(i.get("amount"), "amount")
            if k not in projects:
                lost_m[one_line(i.get("project")) or "(no project)"] += amt
                continue
            billed[k] += amt
            if not yes(i.get("paid")):                   # "Yes", "YES" and " yes" all count as paid
                unpaid[k] += amt
        except ValueError as e:
            flags.append(f"invoices.csv row {n} was skipped: {e}")
    rows, over_n = "", 0
    for k, p in projects.items():
        used, budget = hours[k], p["budget"]
        margin, over = billed[k] - used * RATE, used > budget
        if over:
            over_n += 1
            flags.append(f"{p['project']} is {hrs(used - budget)} hours over budget")
        if unpaid[k]:
            flags.append(f"{p['project']} has {unpaid[k]:,.0f} unpaid")
        e = html.escape
        rows += (f"<tr><td>{e(p['project'])}</td><td>{e(p.get('client', ''))}</td><td>{e(p.get('owner', ''))}</td>"
                 f"<td class='{'bad' if over else ''}'>{hrs(used)} / {hrs(budget)}</td><td>{billed[k]:,.0f}</td>"
                 f"<td class='{'bad' if unpaid[k] else ''}'>{unpaid[k]:,.0f}</td><td class='{'bad' if margin < 0 else ''}'>{margin:,.0f}</td></tr>")
    flags += [f"{hrs(h)} hours are booked to '{name}', which is not in the project list" for name, h in lost_h.items()]
    flags += [f"{m:,.0f} is invoiced to '{name}', which is not in the project list" for name, m in lost_m.items()]
    notes = "".join(f"<li>{html.escape(x)}</li>" for x in flags) or "<li>Nothing needs attention.</li>"
    page = ("<!doctype html><meta charset='utf-8'><title>Studio report</title><style>body{font:15px system-ui;max-width:900px;margin:40px auto;padding:0 16px}"
            "table{width:100%;border-collapse:collapse}td,th{padding:8px;border-bottom:1px solid #ddd;text-align:left}.bad{color:#c0392b;font-weight:600}</style>"
            f"<h1>Studio report</h1><p>Updated {datetime.now():%Y-%m-%d %H:%M}. Built from three exports, no manual steps.</p>"
            f"<h2>Needs attention</h2><ul>{notes}</ul><h2>Projects</h2><table><tr><th>Project</th><th>Client</th><th>Owner</th>"
            f"<th>Hours used / budget</th><th>Billed</th><th>Unpaid</th><th>Margin</th></tr>{rows}</table>")
    write(os.path.join(OUT, "report.html"), page)
    print(f"Report rebuilt: {len(projects)} projects, {len(flags)} things need attention.")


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
