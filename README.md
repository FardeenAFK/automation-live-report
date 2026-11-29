# Live report

Pulls projects, timesheets and invoices into one page, so nobody builds the weekly report by hand.

## The problem it solves

An agency whose numbers sat in separate tools, where managers waited for end-of-week reports.

## Run it

Open it on a screen (the easy way):

```bash
python3 app.py
```

Your browser opens a page with the sample data on the left. Change anything, press **Run the automation**, and the files it makes appear on the right. Nothing leaves your computer.

Or run it in the terminal:

```bash
python3 run.py
```

It needs Python 3.9 or newer and nothing else. It reads the files in `sample/` and writes to `out/`.

## What you get

- `out/report.html`: one page with hours against budget, billed, unpaid and margin per project
- A "needs attention" list: projects over budget, unpaid invoices, and duplicate entries it merged
- `python3 run.py --watch` rebuilds the page whenever a file changes

## To use it for real

Replace the three sample files with exports from the real project, time and finance tools.

## Sending the emails

Emails are saved as drafts (`.eml` files you can open in any mail app). To send them from your own mail account:

```bash
python3 send.py --dry-run
```

That lists what would be sent. Set `SMTP_HOST`, `SMTP_USER`, `SMTP_PASS` and `SMTP_FROM` (see the top of `send.py`), then run `python3 send.py`. Without those, nothing is ever sent.

## Check that it works

```bash
python3 -m unittest discover tests
```

Four end-to-end checks: every output is made, a second run is safe, nothing is sent without a mail account, and the screen runs the tool.

## Where the idea comes from

This is my own demo build of the kind of automation described in a published case study: Greyt (built with Make and Airtable). [Read their story](https://www.make.com/success-stories/how-make-helped-greyt-save-back-office-costs).

I did not build their system and have not worked with them. The sample data here is made up.

More automations: [afk-automations](https://github.com/FardeenAFK/afk-automations)
