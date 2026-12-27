# Qing

Nation site. Live at https://gavinthegoat262.github.io/qing/

## Turn on sign-ups (once, about 10 minutes)
1. Make a new Google Sheet. Open **Extensions > Apps Script**, delete what's there, paste in `sheet/Code.gs` and save.
2. **Project Settings > Script Properties**: add `PASSCODE` with a long passcode. Several random words is good. Never put it in this repo.
3. Back in the editor pick `setup` and press **Run**. Allow it. The Sheet now has its tabs and the starting data.
4. **Deploy > New deployment > Web app**. Execute as: *Me*. Who has access: *Anyone*. Copy the address ending in `/exec`.
5. Paste that address between the quotes in `config.js` and commit.

Share the Sheet only with people who should see ranks and sign-ups.

## Editing the Sheet
Once it's connected, the Sheet is what the site shows. Edit a cell and reload the page. Don't rename tabs or the first row.

- **nation**: name, leader, capital, resident count, flag (an image address, or a file you add here such as `flag.png`), min_fighters.
- **members**: username, town, rank, times. Rank and times need the passcode to see.
- **towns**: occupied is `yes` or blank.
- **sessions**: days that are called off. `from` and `to` like `2026-12-25`, plus a reason.
- **sieges**: result is `active`, `won`, `lost` or `called off`. Only `active` ones show on the front page.
- **posts**: date and text. Shown on the front page after sign-in.
- **signups** and **log**: filled in by the site. The log records every join and leave, under the name the person typed.

Changed the passcode? Edit the Script Property. Everyone has to sign in again.
Changed `Code.gs`? **Deploy > Manage deployments > Edit > New version**, or the change won't go live.

Until the Sheet is connected, the site reads `data.json`. Screenshots are listed there: `"screenshots": [{"src": "shot1.png", "caption": "..."}]`.
