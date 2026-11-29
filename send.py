"""Send the email drafts this automation made. Nothing is sent unless you set up a mail account first.

Set these, then run  python3 send.py :
    SMTP_HOST   mail server (for example smtp.gmail.com)      SMTP_PORT   587 unless your provider says otherwise
    SMTP_USER   your login                                   SMTP_PASS   an app password, never your main password
    SMTP_FROM   the address people will see

Run  python3 send.py --dry-run  to list what would be sent.
"""
import os, smtplib, sys
from email import message_from_bytes

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("AFK_OUT") or os.path.join(HERE, "out")


def drafts():
    found = []
    for d, _, names in os.walk(OUT):
        found += [os.path.join(d, n) for n in sorted(names) if n.endswith(".eml")]
    return sorted(found)


def main():
    items = drafts()
    if not items:
        print("No email drafts found. Run  python3 run.py  first.")
        return 0
    host = os.environ.get("SMTP_HOST")
    if "--dry-run" in sys.argv or not host:
        for p in items:
            m = message_from_bytes(open(p, "rb").read())
            print(f"would send: {m['Subject']}  ->  {m['To']}")
        print(f"{len(items)} drafts. " + ("Dry run, nothing sent." if host else "No mail account set (SMTP_HOST), nothing sent."))
        return 0
    port = int(os.environ.get("SMTP_PORT", "587"))
    with smtplib.SMTP(host, port, timeout=30) as s:
        if os.environ.get("SMTP_USER"):
            s.starttls()
            s.login(os.environ["SMTP_USER"], os.environ.get("SMTP_PASS", ""))
        for p in items:
            m = message_from_bytes(open(p, "rb").read())
            if os.environ.get("SMTP_FROM"):
                del m["From"]
                m["From"] = os.environ["SMTP_FROM"]
            s.send_message(m)
            print(f"sent: {m['Subject']}  ->  {m['To']}")
    print(f"{len(items)} emails sent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
