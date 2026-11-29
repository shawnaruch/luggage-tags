# luggage-tags

QR-code luggage tags. Scanning a tag opens a page with the owner's contact
buttons (call, text, email, save contact), an opt-in "share the bag's
location" button and a message form. Every scan is logged to a Google Sheet
and emailed to the owner.

Live at `https://home.esemay.com/luggage-tags/?t=<tag id>`. GitHub Pages serves
the `gh-pages` branch, which `.github/workflows/publish.yml` copies from
`main` on every push. Only ever edit `main`.

## How it fits together

| Piece | Where | Public? |
|---|---|---|
| Tag page | `index.html`, served by GitHub Pages | Yes, but contains no contact info |
| Backend | `apps-script/Code.gs`, deployed as a Google Apps Script web app | Code only |
| Contact info | "Tags" tab of the *Luggage Tag Scans* Google Sheet | **Private** |
| Scan log | "Scans" tab of the same sheet | **Private** |

The page reads the tag ID from the URL and asks the backend for that one
tag's public fields. Tag IDs are 8 random characters, so one tag can't be
used to find another.

## Checking that everything works

Open `https://home.esemay.com/luggage-tags/test.html` on any phone. It checks
the backend URL, the deployed code version, sheet access, tag lookups, scan
logging and the location lookup, and says how to fix anything that fails.
It uses the fake tag `zztest01` (keep that row in the Tags tab).

## Common tasks

**Change someone's contact info:** edit their row in the Tags tab. Live within
2 minutes. Nothing to deploy.

**Retire a lost tag:** set its Active cell to FALSE.

**Add a tag:**

```sh
python3 tools/make_tag_qr.py --new-id          # prints a random ID
# add a row with that ID to the Tags tab, then:
python3 tools/make_tag_qr.py print/ <id>:"Label"
```

`print/` is gitignored. Never commit QR images or PDFs: they contain the
secret tag URLs.

**Stop your own phone from being logged:** open the page once with `&owner`
added to the URL (`&owner=off` to undo).

## Tags tab columns

`Tag ID`, `Label (private)`, `Active`, `Name`, `Phone`, `Email`, `Bag`,
`Backup label`, `Backup phone`, `Reward`, `Note`, `Notify email (private)`.
Only Name through Note are ever sent to the page. Notify email sends that
tag's alerts somewhere other than the script owner's Gmail.

## Backend setup (one time)

1. Open https://script.new, paste `apps-script/Code.gs`, save.
2. Project Settings: tick "Show appsscript.json", paste
   `apps-script/appsscript.json` over it.
3. Deploy, New deployment, Web app, Execute as Me, Who has access Anyone.
4. Put the `/exec` URL in `BACKEND_URL` in `index.html`.

After changing `Code.gs`, use Deploy, Manage deployments, Edit, New version,
so the URL stays the same.
