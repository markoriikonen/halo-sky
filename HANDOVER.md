# Handover: Halo Sky Atlas (haloskyatlas.com)

Written 23 November 2026 at the end of a long working thread, so that a new session can pick up the work. Read this first, then `README.md` for the data pipeline.

Marko Riikonen drives the science and the design; the assistant implements. He decides halo names, codes and what counts as rare or a first. Ask before changing anything scientific; small layout and code fixes can just be done and reported.

## What exists

| Part | Where | Notes |
|---|---|---|
| Halo Sky Gram | `gram/index.html` | Height gram and low/mid/high gram for any place and period; **5-day forecast** (yesterday, today, four days ahead, past hours shaded, red "now" line); **Humidity** style (relative humidity 50–100 %, dashed 70 % line) |
| Halo Sky Atlas (viewer), the front page | `viewer/template.html` → built to the site root | Modes: High cloud, Mid layer, Seasons (together "the Fingerprints"), Displays. 2,630 sites. The intro sits behind an About button in the header; a one-line News strip (`viewer/news.json`, newest first: date, title, text up to 1000 characters, up to 3 photos in `viewer/news/` with credits; `"displays": [ids]` ties an item to displays; links in news text are written [label](https://…); a photo with `"strip": false` shows only in the opened news; it: their national/world-first flags show with captions, and the pop-up has a button opening their cards; each listed display's card links back with "In the news: <title>", opening the news at that item) sits above the controls and opens a dialog with the full text and earlier items; hidden when there is no news. Display cards: place, observers and date at the top; light and cloud under the halos; then source links and "More from this day" or "…this night" when the light is not the sun (the Log field `more`: one link per line, rest of the line its label; built into `more: [{url, label}]`). The Show switch has Live map (default), Latest additions (the 20 displays most recently entered in the Log, by running number, an automatic camera counting as one; the Log now stores `created` at a display's first save, so a time window can come later) and All displays. Opens on the Displays live map (`setMode("displays")` at the end of the script). Header links to the Gram and Methods; credits in the footer, with no personal name (Marko's wish). Contact: contact@haloskyatlas.com (Porkbun email forwarding to Marko), given in About (with the experimental-site note) and in the footer credits for picture removal requests and display reports. Intro wording approved by Marko: displays "have been seen" (historical displays were not all photographed), and Displays "maps actual halo displays". The status line under the controls gives the number of displays in Displays mode, sites otherwise. The old address `/fingerprints/` is a forwarding page (`viewer/forward.html`) |
| Methods page | `methods/index.html` | Data sources, humidity-derived level cloud (Sundqvist, critical humidity 70 %), why the two grams disagree, IFS upgrades 47r3 (12 Oct 2021) and 50r1 (12 May 2026) |
| Display Log | private Claude artifact `https://claude.ai/artifact/9Fwcbt5GUmJ3oq4N8Lbr9P`; source `displays/entry_template.html` + `displays/forms.json` | Marko enters halo displays here. Data in its database, collection `displays`, document id = running number |
| Old viewer address | Claude artifact `QLgEuMgeaU1XYKTv3nErfs` (public) | A "has moved" page pointing to haloskyatlas.com |

## Hosting and domain

- GitHub Pages serves the **`site`** branch of `markoriikonen/halo-sky`. Code lives on **`main`**.
- `viewer/deploy_site.sh <built viewer folder>` puts the built viewer at the root as the front page, adds the gram, methods, location lists and the `/fingerprints/` forwarding page, writes `CNAME` (haloskyatlas.com) and `.nojekyll`, and force-pushes `site` as a single commit (about 570 MB). Before any build or deploy, `git pull` the repository first: on 24 November 2026 a session working from an old checkout deployed and wiped a day's changes from the live site. The script now refuses to deploy from a copy that is behind `main`. Always deploy with this script: a push without the `CNAME` file drops the domain. `DRY=1 sh viewer/deploy_site.sh site` assembles the site in a temporary folder without pushing, for a local test (serve it with `python -m http.server`).
- Domain **haloskyatlas.com** is registered at Porkbun: four A records to GitHub (185.199.108–111.153) and `www` CNAME to `markoriikonen.github.io`. The domain is verified in GitHub (a TXT record `_github-pages-challenge-markoriikonen`; keep it). HTTPS is enforced. The Porkbun MX and SPF records are kept for email forwarding later.

## Getting a working copy in a new session

The built viewer (page plus about 300 MB of data) is not on `main`. Take it from the live site branch:

```
git clone https://github.com/markoriikonen/halo-sky.git halo-sky
git clone --depth 1 -b site https://github.com/markoriikonen/halo-sky.git sitecopy
mkdir site && cp -r sitecopy/index.html sitecopy/data site/   # this "site" folder is the built viewer folder used below
```

For browser tests, Playwright and Chromium are preinstalled; the page loads d3 and topojson from a CDN the sandbox cannot reach, so `npm install d3@7 topojson-client@3` in a scratch folder and route those requests to the local files.

## Common jobs

**Change the viewer page only** (template edits): `python viewer/build_page.py site`, then `sh viewer/deploy_site.sh site`.

**Change the gram, methods or front page**: edit in the repo, commit, then `sh viewer/deploy_site.sh site`.

**Publish new displays from the Log** (Marko adds or edits displays in the Log, then asks to publish):
1. `git pull` first, and set up the built viewer folder as above if the session is new.
2. Read the whole `displays` collection (db_query on the Log artifact, limit 1000) and write each record's data to its own JSON file. Records whose `updatedAt` is later than the newest `_updatedAt` in `displays/log/displays.json` are the changed ones: look them over (observers, links, halos) and mention anything odd, such as a typo in the notes, before building. Also read the `episodes` collection (db_list) and write it to `displays/log/episodes.json` in the same format as the displays backup.
3. A new session has none of the pictures. Stage the whole `Display images` folder on Marko's PC (`C:\Users\riiko\Downloads\Display images`, about 60 files, at most 50 per staging call). The build regenerates every thumbnail, and a display whose picture is missing loses its thumbnail.
4. `python viewer/displays_build.py <displays json folder> displays/forms.json "<images folder>" site displays/log/episodes.json` (writes `data/displays.js`, thumbnails in `data/disp/`, flags in `data/flags/`; it lists missing pictures and unknown countries). Look at new thumbnails: phone photos are turned upright from their EXIF data.
4b. The build lists notes (and episode names and reasons, as `E1.name`, `E1.reason`, and the labels of the "More from this day" links, as `35.more1`, `35.more2` in line order) without a current Spanish translation: add or renew them in `displays/notes_es.json` (each entry keeps the English it was made from; halo names as in the news, see `viewer/i18n/GLOSSARY.md`).
5. Refresh `displays/log/displays.json` and `displays/log/episodes.json` (see Display Log backup below), commit and push to `main`.
6. `sh viewer/deploy_site.sh site`, then check the `site` branch on GitHub (`gh api repos/markoriikonen/halo-sky/commits/site`); the sandbox cannot open haloskyatlas.com itself. Deploy only when Marko has asked to publish: a safety check blocks the force-push otherwise.

**News items**: Marko writes the text; suggest edits and wait for his go-ahead before publishing. Each item also gets `title_es` and `text_es` (the Spanish, drafted by the assistant, following `viewer/i18n/GLOSSARY.md`: halo names in Spanish, Marko's new names with the card's English name in parentheses at first mention); a photo credit "Credit: X" shows as "Foto: X", other credits go through `es.json`, and `credit_es` / `alt_es` override. A blank line in a news text starts a new paragraph. Add the item at the top of `viewer/news.json` (format in the table above), put its photos in `viewer/news/`, then `python viewer/build_page.py site`, commit, and deploy.

**Change the Display Log**: edit `displays/entry_template.html`, make `displays/index.html` by replacing `/*FORMS*/[]` with the contents of `displays/forms.json`, and republish it to the artifact URL above (keep its capabilities: database plus user). Commit both files.

**Update Fingerprints after new pulls** (Marko runs the pulls and builds on his PC, in `~/Downloads/grams`):
1. Stage from `~/Downloads/grams/openmeteo/`: `fingerprints*.json.gz` (6 files), `season.json.gz`, `season_twilight.json.gz`, `season_night.json.gz`, `season_checks.json.gz`, the folders `layer_windows/`, `layer_windows_all/`, `season_years/` (at most 50 files per staging call), and the six `locations_*.csv` lists.
2. Copy the lists into `locations/`.
3. `python koppen/koppen_sites_update.py <staged fingerprints.json.gz> <koppen_geiger_tif.zip, staged from his grams folder> site`.
4. In the staged folder: `python <repo>/viewer/build.py fingerprints.json.gz layer_windows season.json.gz <site>`.
5. Test, commit `locations/` and `koppen/koppen_sites.json`, deploy.

**Rename or remove sites** without pulling again: `scripts/openmeteo_rename_sites.py` (edit its RENAME and REMOVE tables; it shows the plan first and acts with `go`).

## Open-Meteo and the API key

- The paid subscription ended on 20 November 2026. The pull scripts use the customer endpoints with the key in `~/Downloads/grams/openmeteo/apikey.txt`; for further pulls they would need switching to the free endpoints (non-commercial use, 10,000 calls a day) and pacing.
- **Never** put the API key in code, pages, screenshots or posts, and never use it in a public page. `.gitignore` keeps it out of the repo. The public pages use only the free API from the visitor's browser.
- Climate normals (1991–2020 monthly temperature, precipitation, snowfall, sunshine) were pulled for all sites into `~/Downloads/grams/openmeteo/climate/` but are not shown anywhere yet. Marko has not decided whether to use them.

## Displays map: decisions already made

- **Who, where, when** is the core ("the holy trinity"). A single-display pop-up shows: picture, place, date, observer of the picture ("and N others" in grey). No time of day, no halo count.
- **Firsts are about who**: each first is credited to the observers whose items show it (an item with no Shows list shows every halo); observers with the same halos share a line. World first: pink ★ (#d0306a). National first: the country's flag. **There is no "possible" national first** (since 7 Dec 2026, Marko's decision): every first is only the earliest known, which the legend says once ("A first is the earliest known to the log; an earlier one can always turn up.", also the hover note on the card labels); a first resting on a vague report is a national first on a halo marked uncertain, shown as "National first: X (uncertain)". For one halo in one country there may be several uncertain firsts but only one certain one, and the uncertain ones come before it; the build checks this, and also warns when an earlier display in the log already has the halo as certain ("firsts:" lines). The Log keeps the `nfp` field empty; the build and the page read any leftover `nfp` as `nfc`. When a display has firsts, the observer line of the trinity is dropped. World-first lines are not bold. Before publishing, don't look for missing national firsts in Chinese entries: China has had so many displays that national firsts there are now rare (Marko, 9 Dec 2026; it may change if ice fog chasing starts there).
- **Vertical photo credit** beside the picture, except when one observer or one team stands behind every item.
- The text marks R, O, M, E, B are left out of pop-ups and the Log ("O" reads as zero); the hexagons still draw them as symbols. Marko is thinking about a better design.
- **Hexagon**: the number is the count of halos not marked uncertain. Sides clockwise from the top: plate, random, column, Parry, Tricker, Lowitz. A side is black when its orientation had a rare halo, grey when only common ones (Parry, Tricker and Lowitz have no common halos). The fliphelion counts as rare only within 20° of the equator. Fill by light source: sun #ffa500, moon #cd9b9b, artificial #4876ff, mixed #8d99a6.
- **Several displays** show as one round dot with the count (the stack of three was tried and dropped on 23 November 2026). Several displays at one place open a pop-up of their hexagons; hovering one shows that display, clicking opens its card; a click on the dot pins the pop-up.
- **Live map**: the last 30 days, but at least the 20 latest displays; an automatic camera counts as one display and brings all its displays. **No marker for the latest display** (the map is a record, not a live feed).
- **Automatic camera**: a Log checkbox (`auto`), a small camera mark at the top left of hexagons and dots, "automatic camera" in pop-ups and cards. Vancouver (Runnan Lin) is the first; more cameras are expected.
- The Log uses **"Uncertain"** for what the data still calls `doubtful`. Cloud types: High, Mid, Low, Ice fog, Contrail.
- **Ice Halo Tracker paste**: copying the halo list from a case page on icehalotracker.com and pasting it into the Log's halo box adds the halos in Marko's translation table (`TRACKER_NAMES` in the Log); the rest are listed for manual entry until the display is saved. Lowitz arcs and Parhelic circle are always entered by hand.

## Open items and plans

- **Rename to "Halo Sky Atlas"**: done on 23 November 2026 (the Atlas is the front page, new intro, credits in the footer, `/fingerprints/` forwards). Still open: whether to invite visitors to send in displays once email forwarding at Porkbun is set up.
- **Numeric halo codes**: Marko will replace the letter codes with numbers before adding alternative nomenclatures, still-theoretical halos, blue-edge effects and halo diffraction features (diffraction needs its own group symbol). When he has the old-to-new list, convert the Log records, `forms.json`, the paste table and the site in one go.
- **Spanish version**: deferred until the Spanish halo names are worked out (possibly with Franklin Fernández).
- **Display places as Fingerprints sites**: done for five places while the subscription lasted; later ones would need the free API.
- Ideas not started: ENSO colouring in the Seasons year-by-year pop-up; Virginia display coordinates awaited from the observer; Marko may reconsider whether some random-orientation halos (such as the 46° halo) count as rare; a GitHub organisation for the repo if someone else takes the site over.

## Display Log backup

The Log's records live only in the Claude artifact's database, so a copy is kept in the repository: `displays/log/displays.json` (every record as stored, with its version and save time). Refresh it whenever displays are published: read the `displays` collection (db_list on the Log artifact, limit 1000), write all records to that file, check them against the built `data/displays.js`, and commit. It is also the starting point if the Log ever moves to another home.

## No outside services on page load

China blocks Google services, so the site loads nothing from Google or other outside hosts: the fonts (IBM Plex Sans, IBM Plex Mono, Newsreader, from Fontsource, SIL Open Font License) and the map library (d3 7.8.5, topojson 3.0.2) are served from `assets/` on the site itself. The gram still calls Open-Meteo when a site is chosen. Keep it this way: no Google Fonts, Maps, Firebase, reCAPTCHA or Google sign-in (advice from Runnan Lin, whose icehalotracker.com runs smoothly in China).

## Country borders by point of view

The Displays map draws Natural Earth's de facto borders (`viewer/countries50.json`). Visitors whose time zone belongs to one of the 31 countries with a Natural Earth point-of-view version (China, India, Pakistan, Russia, Taiwan, the US and others) get that country's borders instead, from `viewer/borders_pov/<code>.json`; China's includes its South China Sea line. `viewer/borders_pov_build.py` remakes the files from Natural Earth downloads (instructions in the script); `tz.json` maps time zones to versions. Try one with `?pov=chn`, `?pov=ind`, or `?pov=none` for de facto. The Methods page explains it. Taiwan is not separate on this map in any view, because only land borders are drawn. Still open: how a display card from Taiwan should show its flag and name (Marko's decision when one arrives).

## Where the crystals were, and more light sources (30 Nov 2026)

Kept apart from the halo forms, so no form is duplicated: a halo is one code whatever the setting.
- **Crystals in the air** (`cloud`): High, Mid, Punch hole cloud (added 4 Dec 2026; search also finds it as "cavum"), Low, Ice fog, Contrail, Thrown snow, Falling from trees.
- **Crystals on a surface** (`surface`): Snow surface, Ice surface (azimuth-locked crystals; ordinary forms plus comments for now), Bare ground, Twigs, Windshield. Genuine surface-only halos go into the form list as their own group.
- **`onsurface`**: when a display has both, the halos seen on the surface (set from the halo's menu in the Log; shown on the card as "(on the surface)").
- **Light**: sun, moon, planet (`body`: Venus, Jupiter, Sirius…; colour #b39ddb), fireball (#3fb68b), artificial (`lightsub`: "city" when the City lights button is on). An upper fliphelion with city lights is the "town map in the sky" (the name Les Cowley's Atmospheric Optics used for the Kauttua case); the site name for it is still to be wired in with the nomenclature work.
- The Atlas filters: Light source has Planet/star and Fireball; the Crystals row has Thrown snow, Falling from trees and On a surface.
- **Symbols** (4 Dec 2026, designed with Marko): the card shows the light source and each crystal place as symbols only, with no words; the name appears beside them on hover, keyboard focus or tap. The filter buttons carry the same symbols and serve as the key. Light symbols are drawn in the map's light colours; artificial light is a light bulb, City lights a skyline. Cloud cells are half-circles hanging down: three small for Mid, two big for Low (lower cloud, bigger cells), two small with a gap for Punch hole. High is two cirrus streaks. Crystals are hexagonal plates (ice fog, thrown snow with a shovel, falling from trees), and only surfaces have a ground line. All of them are in `D_SYM` in `viewer/template.html`, with names in `D_SYMNAME`. A new crystal place needs a symbol there; until then it gets a plain hexagon.

## Coordinates from the place list (Display Log)

When place and country are entered and the coordinates are empty, the Log looks the place up in `displays/places/` (published beside the Log page as `places/<letter>.json`, one file per first letter of the country code, about 190,000 places with their state or province, plus states themselves). One match fills the coordinates and gives a "check on the map" link (OpenStreetMap); several (Capanema, Brazil) offer buttons with the state, and picking one also adds the state to the place ("Capanema, Pará"); none offers similar names or asks for the coordinates by hand. Coordinates typed by hand are never replaced. Sources: the countries-states-cities database (npm country-state-city, ODbL 1.0) and GeoNames places over 1000 people (pip reverse_geocoder, CC BY 4.0); `displays/places_build.py` remakes the files. The Log is now published from files (index.html plus places/): republish with publish_files, all of them, or with edit_version for index.html alone.
- **Simulations**: a Log item with "Picture is a simulation" (`sim`) is captioned "Simulation" on the card and in the pop-up instead of the observer's name (the observer stays credited in the card heading). Used when photo permission is not given.

## Spanish version (5 Dec 2026)

- The Atlas page is in English and Spanish. The language comes from `?lang=es|en` (remembered in the visitor's browser), then from that saved choice, then from the browser's languages; the header has an EN | ES switch that keeps the other URL parameters.
- Every visible word goes through `T("English text", {vars})` in `viewer/template.html`; the Spanish is in `viewer/i18n/es.json`, keyed by the English text, with `{n}`-style placeholders. `build_page.py` builds it into the page (`__I18N_ES__`). Text written in the page's HTML is translated at load by matching text pieces and the placeholder, aria-label and title attributes; the About paragraphs and the credits are whole blocks (`data-th` keys `about.1`, `about.2`, `credits`). A missing entry shows the English, so nothing breaks, but **a new or changed English text needs its Spanish entry**: `python viewer/i18n/check_es.py` lists the texts without a Spanish entry.
- Halo names stay in English on the cards (Marko's decision). Display notes are translated in `displays/notes_es.json` (the card shows the English until a changed note is translated again); the Log's "more" labels stay as written. Country names come from the browser (`Intl.DisplayNames`), dates and numbers from `toLocaleString`. The search box understands Spanish phrases too (primicias mundiales/nacionales, luna, niebla de hielo, entre 2016 y 2020…), and ignores accents.
- `viewer/i18n/GLOSSARY.md` fixes the terms (display = despliegue, world first = primicia mundial, ice fog = niebla de hielo…). Franklin Fernández, who tips Marko off about South American displays and speaks only Spanish, is the intended proofreader.
- The Gram page works the same way, with its own Spanish words in `gram/es.js` (loaded before the page script; no build step, the deploy copies the folder). In its drawing code `T` is also a local name for temperature, so the lookup is called `tr` there.
- Not translated: the Methods page (the links to it say "(en inglés)").

## Alternative nomenclatures (Dec 2026, not yet on the site)
Marko is building naming alternatives as spreadsheets, one workbook per group: odd radius plate arcs, Parry arcs, Hastings arcs, their flip arcs and the rotated Parry and Hastings arcs (ten workbooks so far; Marko holds the latest copies). They are the source for a future name switcher on the site.
- **Hierarchy shown to readers:** Orientation class (e.g. "Plate orientation, pyramid crystals", "Parry orientation") → Family, in Marko's sense: same orientation and general raypath (9° plate arcs, flip 18° plate arcs, rotated flip Parry arcs) → the halos, flip arcs beside their mothers, as in his full table. Each group tab has an "Orientation class" and a "Family" column per halo. A family heading follows the reader's chosen term (9° plate arcs / 9° plates / 9° parhelia; "arc" cannot always go: helic arc, zenith arc).
- **Term** (Schemes tab, column C) is the word the names are built on: plate arc, plate or parhelion. It is not a family.
- **Group** (a tab) is the unit a naming scheme is chosen for: a scheme can span several families (Raypath rotation and Observability ranking run across all the odd radius radii). No mixing of schemes within a group.
- **Choice trees:** the reader chooses term and scheme once per tree, and derived tables follow: odd radius plate arcs with their flip arcs; Parry arcs with flip Parry, Hastings, flip Hastings and all the rotated arcs. The derived tables' Schemes tabs explain how each scheme behaves there; they are not separate menus.
- **Inheritance rules:** a flip name is "flip" + the parent's name + ' or '' for an apostrophe pair (' = reflection off the horizontal face on the other side from the parent's pyramid or inclined faces, '' = the same side; only two-raypath arcs with a horizontal-face reflection are split). A Hastings raypath is the Parry raypath with basal face 1 written second (35 → 315, 364 → 3164). Rotated arcs take the mother's name plus a/b and rb/br (rb/br in parentheses outside Alphas & nums); their Orientation-raypath name uses the general raypath, "Par like3647". Orientation-raypath keeps "pla" or "Par", which name the orientation.
- **Observation status:** x = observed, p = pending confirmation, ? = uncertain, empty = not observed. Codes 300–487 in the workbooks are placeholders until Marko's numeric halo codes are set.

## Editing the Log from here (6 Dec 2026)

- The assistant can fix a record directly (db_write with ifVersion), but **the Log page Marko has open keeps its own copy of each record**: if he saves a record there after the assistant changed it, his save brings back the old values (this happened to the Carora name fix). After any edit made from here, ask Marko to reload the Log, and before publishing read the record again to check that the change is still there.

## Plans for the cloud move

- After the move to Supabase, Marko wants voting on the status of critical halos (for example whether a national or world first stands), so that the site's judgements are no longer his alone. A first stays a first even though an earlier record may be found one day; it is not marked uncertain for that reason.

## Halo episodes (7 Dec 2026)

- A **halo episode** joins displays at several places that Marko judges to come from one weather situation on the same day or night (the same cirrostratus sheet; the same ice fog night in one air mass). Each place keeps its own Log entry and card; the episode is a layer on top, openly a judgement. Name chosen with Marko: "halo episode" (*episodio de halos*), not "outbreak" or "event".
- **Log**: each display has an `episode` field (E1, E2…). The Episode box under "More from this day or night" suggests displays within a day and 3000 km, nearest first; "Same episode" links them (the partner is updated when the display is saved), "Leave the episode" unlinks. The `episodes` collection holds each episode's `name` (empty: the site makes one from the date and countries), `reason` ("Why one episode", shown on the card), and `photo` (`"<display id>|<image file>"`, empty: the first place's pop-up picture).
- **Log save guard**: the Log remembers each display's saved time when it is opened. If the record is saved elsewhere meanwhile (Claude's direct edits, another window), a clean form reloads itself and a form with unsaved edits refuses to save, so stale copies no longer overwrite newer data. Direct edits from here must therefore always set `updated` too.
- **Site**: the build passes episodes with at least two places (`episodes` in `data/displays.js`). A member's card has a line that opens the **episode card** (dashed border, no observers: one picture with its credit, the halos of all places together, firsts with flags but no names, a small map, the member places each opening its own card, the reason, and a note that the joining is the log keeper's judgement). Pointing at a member on the map (or at a merged dot holding one) draws dashed lines and rings to the dots holding the other places, only while pointed at (a permanent line would read as a track). **Map pop-up placement** (`keepClear`, `cleanSpot`): the pop-up of a dot is set beside the dot, not at the pointer, on the side that covers least of what should stay in view: the episode's other places and the dashed lines to them count most, any other dot a little, the dot itself is never covered; the first spot (above right) wins when all are clean. The chosen spot is kept while the pointer stays on the dot. Pop-up pictures carry their size (`tw`, `th` from the build), so the pop-up's size is known before the picture loads. The episode card has its own hexagon at the top: the same symbol as a display card (fill = light, number = halos, sides = crystal orientations, star/pennant and marks), but for all places together (`epHexSVG`, flags from `aggFlags`, count = halos certain at one place at least), inside a dashed outline so it is not read as one sky. The episode card's small map is drawn at 270 × 220 px and splits dots that are 14 px apart, so places like Madrid and Aranjuez (44 km) stay apart. The Live map and Latest additions count an episode as one, like an automatic camera.


## Either/or groups, the vote flag and permanent links (16 Dec 2026)
- **Either/or groups** (Log field `alts`: lists of two or more halo codes of the display). Meaning: one or both are there, not decided ("and/or"; a vote may later settle A, B, both or neither). In the Log: a halo's menu → "Either/or with…", click the other halo(s); tokens show "or A", "or B" per group. On the Atlas a group is one dashed chip "X / Y" (hover: one or both there, not decided); it **counts as one halo**; it lights a hexagon side, or gives the O/⊕/M/R/E/B mark, only when every member would; a first on a member reads "(either/or)". Episode cards: a group stays a group unless one of its halos is certain (and not grouped) at another place. The build drops group members not in the display's halos and halos in two groups, and says so. Example: Brazil 2026-08-28 (display 44), lower deepcave Parry / 24° column arc B. The odd-radius "rand-col"/"rand-pla" codes (20RC, 24RC, 20RP, 24RP) are meant to be retired in favour of groups (Marko agreed; not yet removed from the form list). 24° column arc B is the pyramid-prism one (Marko, 16 Dec).
- **Vote flag** (Log field `vote`: codes put to the vote by the log filler, menu "Put to the vote"). Stored only; not shown on the Atlas until the voting exists (after the Supabase move). Agreed voting design: traffic light per halo (red not there / yellow maybe / green there), each group member voted separately; a quorum (3–5 votes) and two thirds for green or red, otherwise yellow (uncertain is a respectable outcome); fixed expiry, reopening when the evidence changes; a one-line reason per vote (at least for red on a first); counts public, voters named; observer and log filler may vote, marked; only flagged halos go to the vote, firsts first.
- **A copy of the Log page** (the artifact's index.html, version 1797421693-0252) is kept in displays/log/log_page.html as a backup; the live page is the artifact.
- **Display numbers are never reused**: the Log keeps the highest number ever given in `meta/ids` (`last`), and a new display gets max(that, highest existing) + 1. Set to 44 on 16 Dec 2026.
- **Permanent pages**: the build writes haloskyatlas.com/d/<id>/ for each display and /e/<id>/ for each episode (title, description, picture for link previews; sent on to /?d=<id> or /?e=<id>, keeping ?lang). The Atlas opens that card and turns the map to it (a country-only place waits for the borders). Every card ends with its permanent link; a click copies it. deploy_site.sh copies the d/ and e/ folders. These links must survive the Supabase move: keep the numbers and the domain.
- **Order of the big steps** (Marko, 16 Dec): nomenclature and the neutral h-codes first, then the Supabase move with the final codes (accounts, voting, submissions from Chinese observers). No hurry for the move.

## The Show slider (16 Dec 2026)
- Under Show, one slider whose meaning follows the button. **Live map**: days back, stops 1–10, 15, 20, 25, 30, 45, 60, 90 (beyond that the From/To year selectors). A display is in the window when its date, or end date, is at or after today minus N days ("1 day" = yesterday and today; times are often unknown, so no hours). The window is exact: an empty one says "nothing in the last N days; the latest display is from …". The page starts at the shortest stop holding at least 10 displays (`LIVE_START_MIN`; an automatic camera or an episode counts as one), so the slider always shows the real window. **Latest additions**: how many, stops 5–30 by 5, then 40, 50; default 20. **All displays**: no slider.
- The setting goes into the address (?days=7, ?latest=10), so a link shares that view. A permanent link to a display or episode outside the current Live map switches the map to All displays, so its dot is there.
- Possible later: a moving window with a play button (a 10-day window stepping through a season).
