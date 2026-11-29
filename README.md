# Live report

Pulls projects, timesheets and invoices into one page, so nobody builds the weekly report by hand.

![The tool running on its sample data](docs/demo.gif)

## Why this is useful

**Who it is for.** Agency and studio owners, and anyone who runs projects for clients.

**What goes wrong by hand.** Someone spends hours each week exporting from three tools and pasting into a spreadsheet. The report is out of date by the time it is read, and a project that is over budget or an invoice that is unpaid is noticed weeks late.

**What changes.** One page is always current. Problems are listed at the top: projects over budget, unpaid invoices, hours booked to a project that does not exist, and duplicate entries it merged.

The agency in the original story cut admin from three full-time roles to half of one. That figure is theirs, from what they have published, not a promise about your business.

![Three jobs done by hand become outputs made automatically](docs/how-it-works.svg)

## Try it in one minute

```bash
python3 app.py
```

Your browser opens a page with the sample data on the left. Change anything, press **Run the automation**, and the files it makes appear on the right. Nothing leaves your computer.

Or run it in the terminal with `python3 run.py`. It needs Python 3.9 or newer and nothing else. It reads `sample/` and writes to `out/`.

## What you get

- `out/report.html`: one page with hours against budget, billed, unpaid and margin per project
- A "needs attention" list: projects over budget, unpaid invoices, and duplicate entries it merged
- `python3 run.py --watch` rebuilds the page whenever a file changes

## When the data is messy

- `yes`, `Yes` and ` YES ` all count as paid.
- Numbers typed as `7,5`, `8h` or `$9,000` are read correctly.
- Hours or invoices for a project that is not in the project list are flagged at the top, never dropped.
- A row it cannot read is flagged with its file and row number; the report is still built.
- A project listed twice is merged, and flagged if the two budgets differ.

## Sending the emails

Emails are saved as drafts (`.eml` files you can open in any mail app). `python3 send.py --dry-run` lists what would be sent. To send from your own mail account, set `SMTP_HOST`, `SMTP_USER`, `SMTP_PASS` and `SMTP_FROM` (see the top of `send.py`) and run `python3 send.py`. Without those, nothing is ever sent.

## Check that it works

```bash
python3 -m unittest discover tests
```

## To use it for real

Replace the three sample files with exports from the real project, time and finance tools.

## Where the idea comes from

This is my own demo build of the kind of automation described in a published case study: Greyt (built with Make and Airtable). [Read their story](https://www.make.com/success-stories/how-make-helped-greyt-save-back-office-costs).

I did not build their system and have not worked with them. The sample data here is made up.

More automations: [afk-automations](https://github.com/FardeenAFK/afk-automations)

More automations: [afk-automations](https://github.com/FardeenAFK/afk-automations)

More automations: [afk-automations](https://github.com/FardeenAFK/afk-automations)
