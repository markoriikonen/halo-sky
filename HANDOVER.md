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
Marko is building naming alternatives as spreadsheets for a future name switcher on the site. Everything is in `names/` on `main`: 24 workbooks, the scripts that build them, his source tables (`names/in/`) and the ray tracers (`names/tools/`). `names/README.md` says how to run them. The folder is public on purpose: Marko would be glad if others took the work up. It is not part of the deployed site (`deploy_site.sh` copies only the viewer, gram, locations, methods and assets).

**Hierarchy and terms**
- **Family**: same orientation and general raypath (9° plate arcs, flip 18° plate arcs, rotated flip Parry arcs). Families are settled ("sacred"), and a family stays within one orientation. A family with a single halo gets no heading. Vanilla and flip arcs are separate families.
- **Term** (Schemes tab, column C): the word the names are built on (plate arc, plate, parhelion). It is not a family. A family heading follows the reader's chosen term (9° plate arcs / 9° plates / 9° parhelia). "Arc" cannot always go (helic arc, zenith arc).
- **Naming group** (agreed Dec 2026): the families whose names follow from one scheme choice, i.e. one choice tree. The reader chooses term and scheme once per naming group, and derived tables follow (flip arcs, Hastings, rotated arcs). The derived tables' Schemes tabs explain how each scheme behaves there; they are not separate menus. A workbook tab is only storage. One group can hold one family (Parry arcs) or many (odd radius radii). No mixing of schemes within a group. This replaced the earlier idea that a group must be uniform; "Parry/Hastings is the odd one" and "tangent and Wegener must split" were withdrawn.
- **Classification tree** for readers to browse (proposed Dec 2026, not built), kept apart from the naming groups:
  1. atmospheric or surface halo;
  2. orientation: plate, column, Parry, Lowitz, random, other (Tricker orientation, multiple scattering, unknown);
  3. faces used: prism and basal, or pyramid;
  4. wedge after unfolding: 0° (reflection, white), 60°, 90°, the pyramid wedges, with classes labelled by radius (reflection, 22°, 46°, 9°…);
  5. family;
  6. halo.
- **Collections**: tags and views across the tree, not part of it: point arcs, helic arcs, zenith arcs, parhelic circles, doppelgängers.
- **Marko's short group names**: Odd radius random, Odd radius plate, Odd radius column, Odd radius Parry, Parry-Hastings, Pole arcs (missing from his list; added), Tape, Ounasvaara, 46° lateral, Tangent-Wegener, Diffuse halos, Helic arcs. New groups get short names from the start. The workbooks still carry the long ones (PARRY ARCS, FLIP PARRY ARCS…), to be changed at consolidation.

**Naming rules**
- **Inheritance**: a flip name is "flip" + the parent's name, plus ' or '' for an apostrophe pair. ' is a reflection off the horizontal face on the other side from the parent's pyramid or inclined faces; '' is the same side. Only two-raypath arcs with a horizontal-face reflection are split.
- **Hastings raypaths**: the Parry raypath with basal face 1 written second (35 → 315, 364 → 3164).
- **Rotated arcs**: the mother's name plus a/b and rb/br (rb/br in parentheses outside Alphas & nums). Their Orientation-raypath name uses the general raypath ("Par like3647"). Orientation-raypath keeps "pla", "Par" or "col", which name the orientation.
- **142°/98° labels**: each rotated arc is its vanilla arc turned exactly 120° about the c-axis. The rb arc carries the mother's own deviation 120° further (142° = 22° + 120°); the br arc turns it 120° back (98°). Checked to 0.0001° for all six Parry and six Hastings mothers. In column orientation the solar-vertical edges lie at 21.84° (tangent arc), 141.84° (rotated A) and 98.16° (rotated B) at every elevation.
  - A number replaces "rotated" ("142° tangent arc", "142° Parry A1", "flip 142° Hastings A1"); a letter label drops the 22°.
  - The four rotated Parry/Hastings workbooks have four "…, 142°/98°" schemes, with an Options choice to show (rb)/(br) after the name.
  - The same numbers will serve the plate parhelia (142° and 98° parhelia).
- **Observation status**: x = observed, p = pending confirmation, ? = uncertain, empty = not observed. Codes 300–846 are placeholders until the h codes are set. No rotated tangent, Wegener, Parry or Hastings arc has been observed.

**Self-crossings and point arcs**
- **The four points**: helic (the light source), fliphelic (its horizontal mirror image), anthelic, flipanthelic.
  - A prism-only arc with a horizontal c-axis lies, for each crystal azimuth, on a circle through the helic and fliphelic points.
  - One basal reflection puts it on a circle through the anthelic and flipanthelic points.
- **The four point arcs**: the helic, fliphelic, anthelic (Tricker) and flipanthelic arcs. Each is its own family. They map onto the Parry world: helic = vanilla, fliphelic = flip, flipanthelic = helic + basal reflection (357 → 3157, the Hastings type), Tricker = fliphelic + basal.
- **Point arcs as a collection**: any arc that self-crosses one of the points over any elevation range, however small (Tricker and flipanthelic: −30…+30°; Bottlinger's rings count).
- **Helic arcs in Tape's wide sense** (Streetlight Halos): any halo from reflections off faces at a nearly constant tilt. The parhelic circle is the 90° helic arc, the subsun/supersun the 0° helic arc, and Bottlinger's rings roughly 8° helic arcs. A tilt-β helic arc passes the helic point for light elevations ≤ β. The flip-parhelic circle is the 90° fliphelic arc.
- **Mapping rule (Marko, Dec 2026)**:
  - An arc self-crosses a point if the curve its raypaths map out passes through it, even if no single raypath carries light there.
  - A flip arc inherits its mother's crossing at the flipped point (fliphelic↔helic, anthelic↔flipanthelic) over the same range.
  - An arc whose map only ends at the point is a pseudo-crossing, noted but not marked (rotated tangent arc B at the helic point, up to 29.2°).
  - Crossing spots other than the four points are left out ("they will never be observed").
- **Crystal shapes**: Marko uses any convex cross-section that does the job (regular, triangular, diamond, trapezoid), so light ranges are traced with `names/tools/halotrace_any.py` (direction only), not with a regular hexagon. A regular hexagon wrongly left 24 flip raypaths without light.
- **Results** (any shape), in the tangent-Wegener workbook's "Self-crosses at" column:
  - tangent arc: fliphelic 11–23°;
  - rotated A: fliphelic 29–81°;
  - rotated B: fliphelic 5–49°, plus the helic pseudo-crossing;
  - Wegener arc: anthelic 16–79°;
  - rotated Wegener A: anthelic 0–19° and flipanthelic 0–47°;
  - rotated Wegener B: anthelic 30–51°.
- **The rotated Parry/Hastings check** is `rotated_arcs_self_cross_check.xlsx`, on Marko's computer (sent to him). It confirms his marks and found the anthelic crossings of rotated Hastings A1/B1 and E1/F1 (and their flips' flipanthelic ones). No tangent-type column arc crosses the helic point. In Parry orientation only flip arcs do, and only by mapping: their two raypaths meet at the point.

**Groups written so far (22 Dec 2026)**

| Naming group | Workbooks |
|---|---|
| Odd radius plate | odd radius plate arcs (`…_schemes.xlsx`), flip |
| Odd radius column | odd radius column arcs |
| Odd radius Parry | odd radius Parry arcs, flip |
| Parry-Hastings | Parry, flip Parry, Hastings, flip Hastings, rotated Parry, rotated flip Parry, rotated Hastings, rotated flip Hastings |
| Pole arcs | pole arcs, flip (plate and Parry; pole arcs and their extensions); MS pole circles (multiple scattering, with their flips) |
| Indirect-light halos | indirect light (two-crystal halos that are not pole circles, and halos lit by a reflection from a surface) |
| Branched plates | branched plates, with flips |
| Lowitz | Lowitz and alternate Lowitz orientation, with interim names for alternate Parry (a survey with naming options, not the final table) |
| Plate parhelia | 22°, 142°, 98° and 120° parhelia with their flips |
| Random halos | 22°, 46° and 120° halos, and the front and rear diffuse 120° halos (group: Diffuse halos) |
| Odd radius random | odd radius circular halos |
| Tape | Tape arcs, flip (Tape, Tape extensions, anti-Tape, anti-Tape extensions) |
| Ounasvaara | Ounasvaara arcs, flip (arcs and extensions) |
| 46° lateral | 46° lateral arcs (column; 46° lateral arcs, extensions, anthelic 46° lateral arcs, anthelic extensions) |
| Tangent-Wegener | tangent and Wegener arcs (column; tangent arc, rotated tangent arcs A/B, Wegener arc and anthelion, rotated Wegener arcs) |
| Diffuse halos | diffuse arcs, diffuse halos (rear and front of each; the random ones may become "diffuse circular halos") |
| Helic arcs | helic arcs part 1: 62°, 28° and 64° pyramid helic and fliphelic arcs, plate and Parry |

**Multiple scattering, pole circles (first part of work order step 1; 22 Dec 2026)**
- `halo_names_ms_pole_circles.xlsx`, built by `build_ms_pole.py`, sorts out Marko's table `names/in/pole2/Pole_arcs_Pole_circles_modified.xlsx`. Its last tab says what became of each row of that table.
- It is the third table of the Pole arcs naming group: the reader's scheme, wording and extension name carry over (the wordings are imported from `build_pole.py`). "MS" follows the orientation word: plate zenith circle, plate MS zenith circle.
- **Doppelgängers have their own rows** (Marko): plate and Parry MS zenith circles are different halos, as are the plate and Parry zenith arcs. Birefringence even puts plate and Parry refraction halos at slightly different positions.
- Halos: zenith, nadir and horizon circles (parhelic circle + pole arc), upper and lower 22° circles (parhelic circle + tangent arc, the Bravais circle; only the upper one observed), the integrated zenith and nadir arcs (horizon glow + zenith or nadir arc), the six Parry circles (parhelic circle + Parry arcs, the Parry doppelgängers of the Bravais circle: "MS upper vex Parry circle", or "upper vex Parry Bravais circle" in the options with persons' names), and the flips. An integrated horizon arc cannot exist: the horizon arcs need light from beyond 58° elevation.
- **Names Marko settled**: "integrated zenith arc" stays, as observers use it (the glow makes endless zenith arcs, integrated together), never "integrated zenith circle"; "fixed zenith circle" is the other option. "Barwick arc", in style with Kern arc and Dufay arc, though it is a full circle.
- **Persons' names for the extensions, four options**: all-Kern, all-Dufay, all-Barwick, and Dufay (plate), Kern (Parry), Barwick (multiple scattering). In the last one a display with both kinds can be called Dufay-Barwick. The plate extensions have two raypaths (135 and 136) and are named after the main one (pla 135).
- The pole arcs workbooks gained the extension option "circle" (plate zenith circle, upper horizon circle, pole circle A). It fits plate orientation, where 135 and 136 together make a full circle (352 and 362 likewise); the Parry one (312) covers only about 170–245° of azimuth, which Marko accepts.

**Indirect-light halos (23 Dec 2026)**
- **Term settled with Marko**: indirect-light halos are halos whose light source is not the sun itself but something it lights. Three classes: multiple scattering (another crystal's halo), horizon glow, reflected light (from a surface). He dislikes "secondary".
- **"surface", not "water", in path names** (Marko: the reflection flipsun has very likely come from bright ice too): surface–tangent arc = reflection tangent arc. Not to be mixed up with surface halos, made by crystals lying on a surface.
- `halo_names_indirect_light.xlsx`, built by `build_indirect_light.py` from Marko's list of paths, holds the ones that are not pole circles. Four schemes: path (parhelion–tangent arc), short names (44° parhelion), short names with places (Borlänge arc), orientation-raypath. Marko rejects shortened words (tanarc, zenarc, horarc, hortanarc, parhcircle).
- **One row for both orders of the two crystals** (Marko): the path name reads both ways, parhelion <-> tangent arc. No "tangent arc of the parhelion" scheme.
- **Integrated arcs**: the glow above the horizon works through 13 and the glow below it (snowy ground) through the flip nadir arc 213, at the same place, so the integrated arcs have both raypaths and no flips. There is no integrated tangent arc: the tangent arc follows the light elevation, so the glow is smeared out.
- **Parry arcs in two-crystal halos**: only the descriptive names (upper and lower vex, shallowcave, deepcave), one row per arc, for tangent arc–Parry, Parry–Parry, parhelion–Parry, Parry–flipsun, Parry–flip parhelion, surface–Parry and zenith arc–Parry. A mirrored arc goes by the arc that is mirrored (upper vex Parry–flipsun = MS flip upper vex Parry).
- **46° and 49° Parry, no 44° Parry** (Marko's question, answered with exact geometry in `parry_geometry.py`): the same Parry arc twice comes to 46.0° from the light at the closest, two neighbouring arcs to 49.4°; tangent arc–Parry reaches 43.7°. Only ten same-side pairs exist.
- The 0° halos (0° parhelion, 0° tangent arc, 0° Parry) are listed for completeness; they lie on the light source.
- The rows Claude added (flip 44° parhelion, flipsun–22° halo, flip parhelion–Parry, zenith arc–Parry) were accepted by Marko; the Proposed by column shows them.
- The place name is **Naapurinvaara** arc (Marko: the official spelling).
- `names/tools/two_crystal_sim.c` is the simulation behind the "How bright" tab (`ms_scores.json`: for each halo and sun elevation, above and below the horizon: contrast, elevation, azimuth, distance from the sun).
- **flipsun / fliphelion is to be a reader's option everywhere** (Marko). The diffuse arcs workbook has "fliphelion" fixed in its names: add the option at consolidation. The plate and Parry flipsuns have no table yet (step 5).

**Branched plates (23 Dec 2026)**
- `halo_names_branched_plates.xlsx`, built by `build_branched_plates.py`; simulation `names/tools/branched_plate_sim.c` (one plate with a non-convex outline).
- One crystal lit by the sun is single scattering, however many times the light enters it, so these are neither multiple scattering nor indirect light. Proposed place: plate orientation, branched plates as a crystal shape beside the pyramidal ones. Marko agrees that 46PH leaves multi-scattering.
- Observation status (Marko): 46° uncertain. He has probably seen it in a spotlight display in Rovaniemi, but it needs a crystal sample as proof and none was taken. 49° not observed.
- Two coloured parhelia: 46° (35|35, 46.0°) and 49° (35|46, 49.4°); | marks the gap. Both are halos of the sun near the horizon, and the 49° one depends on the depth of the notch between the branches. Marko left out the air-gap parhelia at 29° and 65°: they need thick crystals. "Branched plates" is settled as the group name.

**To change in the Log when it is rebuilt after these hierarchies** (no priority, Marko 23 Dec 2026; leave the Log alone until then): 46PH out of multi-scattering; NVA is spelled Naapurinvaara arc. Lowitz: add the Lowitz helic arc, flipanthelic arc and flip parhelic circle and the twelve 120° arcs (only 120A, adj 120° flip-parhelic arc C, is there now); take out LPC, which does not exist; replace PLLOA–PLLOC and PALOA–PALOC by LOA–LOC with a suborientation button (see below).

**Lowitz and alternate Lowitz orientation (24–25 Dec 2026; the last part of step 1)**
- `halo_names_lowitz.xlsx`, built by `build_lowitz.py`, from the options in Marko's nomenclature paper and his corrections of 25 and 26 Dec. 46 rows: 22°, flip-parhelic, 46° and 120° arcs, point arcs and circles, and the alternate 22°, 46°, 120° and point arcs. Theoretical halos are included on purpose (Marko). Seven schemes; the family word is an option (Lowitz arc, parhelic arc, 22° contact arc).
- **Marko's wishes**: no Lowitz proliferation (he saw one arc), so "parhelic arc" (from Walter Tape's "subparhelic arcs") is offered wherever "Lowitz" stands. "alternative" and "alt" beside "alternate". Tricker is not used in halo names. No "Parry this and Parry that" for alternate Parry.
- **120° arcs: six parhelic and six flip-parhelic** (Marko's finding from simulations, confirmed with `tools/lowitz_sim.c`). What counts is whether the two reflecting prism faces are adjacent or alternate: 3568 = b56b (adj A), 4673 = b34b (adj B), 5784 = b45b (adj C, the observed flip arc 120A); b35b, b46b, b57b (alt A, B, C). **Same look, same letter, whatever the faces** (Marko). In the alternate orientation adj and alt change places, and so do the raypaths of A and B: alternate adj A = 4673, b34b looks like the classic alt A.
- **Liljequist arcs**: concave = 3b5 (A, Log CLA), convex = 4b6 (B, VLA). 5b7 (C) is convex with an arrowhead at the flip parhelion and has not been seen, which puzzles Marko. 3b5 shoots past the Parry arc 35 in photos, so names that tie these arcs to Parry arcs are doubtful.
- **Circles and point arcs** (Marko): Lowitz makes the flip parhelic circle, helic arc and flipanthelic arc; column the parhelic circle, fliphelic arc and Tricker arc; Parry all six. There is no Lowitz parhelic circle.
- **Alternate Parry**: faces 3 and 6 vertical, 4 and 5 up, 7 and 8 down. The arcs are vex (46, 73), vexcave (35, 37; Marko prefers it to vex-shallowcave) and deepcave (57, 84). "V arc" is out: V is used for shapes.
- **Orientation letters**: the letter draws the crystal and is never the first letter of the name. O random, Z Parry, N alternate Parry (Marko's), I plate, H column, S Lowitz, U alternate Lowitz (Claude's, accepted 26 Dec). Moilanen waits. I and O look like 1 and 0; Marko lets it be, as the letters are experimental.
- **Checked by ray geometry** (`lowitz_geometry.py`): the alternate 46° arcs 13 and 31 are exact replicas of the supralateral and infralateral arcs.
- **Suborientations** (Marko): plate, intermediate, Parry, full. An option of the halo, not separate halos: several can be chosen, full rules out the others, the count is one halo.

**Plate parhelia and random halos (work order steps 2 and 3; 29 Dec 2026)**
- Both built by `build_parhelia.py`; brightnesses with `tools/prism_sim.c`, positions and shares in `parhelia_facts.json`.
- Parhelia: named by degrees, or as rotated 22° parhelia with the label options of the rotated tangent arcs (142° = 3457 unit = A = rb, 98° = 3653 unit = B = br); Marko approves A / B. The 98° parhelia have not been observed. "Upper flip" and "lower flip" tell the place relative to the light.
- **120° halo = 3568 alone** (Marko): only light that enters through a prism face reaches 120° itself. 1342 and 1352 are **diffuse 120° halos** (his idea): front without, rear with an odd number of basal reflections. The front one never goes beyond 120° and the rear one never inside it. 3b568 is kept in the rear one (Marko): it has no dark gap at 120°, is the brightest of them, and ends in a blue edge 30° from the antisolar point that may be observable with diamond-shaped crystals. 1342 and 1352 stay one halo on each side (Marko).
- **Odd radius circular halos**: `halo_names_odd_radius_circular_halos.xlsx`, built by `build_odd_random.py`, codes 1360–1365 (9°, 18°, 20°, 23°, 24°, 35°). Schemes: degrees, faces (Claude's, for Marko to judge), orientation-raypath; term halo / circular halo / ring as for the 22° and 46° halos. No persons' names, not even as search aliases (Marko): for most of them it is not certain who saw them first, and wrong attributions are not to be spread. 13-6 and 3-16 (and the like) are one halo in random orientation. Its last tab gives wedges and radii.

**Marko's updated halo list (26 Dec 2026, not in the repo)** is only a guide to what is still missing; the tables are the reference, and slips in the list are not to be chased (Marko). Of its 400 halos 285 had naming tables on 26 Dec.

**Known disharmonies, to settle at consolidation**: basal-reflection counterparts are handled three ways. "Extension" means different reflections in different orientations: 312 is a pole arc extension in Parry but the anthelic 46° supralateral arc in column, and 351 is an Ounasvaara arc in Parry but a 46° lateral extension in column. The Helic arcs group mixes flip and vanilla families. Pole arcs and Helic arcs span orientations. The odd radius plate workbook predates the Family column (orientation written "plate").

**Work order** (agreed Dec 2026; Marko feels everything has to be written before the system can be judged):
1. ~~Survey multiple scattering and Lowitz orientation as lists only.~~ Done 26 Dec 2026, with naming tables, so steps 4 and 6 and the Tricker part of step 7 are largely done too.
2. ~~Plate parhelia: 22°, 142°, 98° and 120°, with their flips.~~ Done 29 Dec 2026.
3. Random orientation: 22°, 46° and 120° halos (the 87° and 116° clouds, the diffuse-c halo and the random flipanthelion are in the diffuse halos already). The odd radius circular halos too. Done 29 Dec 2026.
4. Lowitz orientation.
5. Reflection halos and helic arcs in Tape's sense: the point-arc quartet with its doppelgängers, Bottlinger's rings, parhelic circles, the fliphelion.
6. Multiple scattering.
7. Tricker orientation, unexplained halos and surface halos.
8. Blue edges (chromatic edges of the reflection halos; also the one of 3b568 in the rear diffuse 120° halo) and diffraction effects (Jensen arcs, red rims, Beijing and Juva fringes). Added 29 Dec 2026.
9. Consolidation: short group names, a radius-class column and a collections column, the odd radius plate layout, the postponed fixes below, this handover.

**Postponed on purpose** (fix once all groups are in, since later groups may raise more such changes):
- Raypath names of arcs with several raypaths: use "flip" + the parent's raypath name instead of listing them all (as in the helic table, "flip Par like13,16"), and keep the full lists in the Raypath column.
  - This affects flip Ounasvaara (all 16), flip Tape (8, e.g. "Par 51782,51862,51372" → "flip Par 5182") and rotated flip Parry and Hastings (4 each; their parents need tracing).
  - In anti-Tape and many other pairs the non-flip arc has the single raypath, so its name is what gains the "flip".
- Halo codes: switch every workbook to neutral codes, "h" + four digits in blocks with breathing space.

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
- **Either/or groups** (Log field `alts`: lists of two or more halo codes of the display). Meaning: one or both are there, not decided ("and/or"; a vote may later settle A, B, both or neither). In the Log: a halo's menu → "Either/or with…", click the other halo(s); tokens show "or A", "or B" per group. Chip styles (17 Dec, Marko's choice E): certain halos a 2 px full line in the text colour; uncertain ones grey dashes; either/or groups purple dashes on a light purple tint; the dashes are drawn with border-image SVGs (8 on, 5 off). On the Atlas a group is one dashed chip "X / Y" (hover: one or both there, not decided); it **counts as one halo**; it lights a hexagon side, or gives the O/⊕/M/R/E/B mark, only when every member would; a first on a member reads "(either/or)". Episode cards: a group stays a group unless one of its halos is certain (and not grouped) at another place. The build drops group members not in the display's halos and halos in two groups, and says so. Example: Brazil 2026-08-28 (display 44), lower deepcave Parry / 24° column arc B. The odd-radius "rand-col"/"rand-pla" codes (20RC, 24RC, 20RP, 24RP) are meant to be retired in favour of groups (Marko agreed; not yet removed from the form list). 24° column arc B is the pyramid-prism one (Marko, 16 Dec).
- **Vote flag** (Log field `vote`: codes put to the vote by the log filler, menu "Put to the vote"). Stored only; not shown on the Atlas until the voting exists (after the Supabase move). Agreed voting design: traffic light per halo (red not there / yellow maybe / green there), each group member voted separately; a quorum (3–5 votes) and two thirds for green or red, otherwise yellow (uncertain is a respectable outcome); fixed expiry, reopening when the evidence changes; a one-line reason per vote (at least for red on a first); counts public, voters named; observer and log filler may vote, marked; only flagged halos go to the vote, firsts first.
- **A copy of the Log page** (the artifact's index.html, version 1798816729-066b) is kept in displays/log/log_page.html as a backup; the live page is the artifact.
- **Display numbers are never reused**: the Log keeps the highest number ever given in `meta/ids` (`last`), and a new display gets max(that, highest existing) + 1. Set to 44 on 16 Dec 2026.
- **Permanent pages**: the build writes haloskyatlas.com/d/<id>/ for each display and /e/<id>/ for each episode (title, description, picture for link previews; sent on to /?d=<id> or /?e=<id>, keeping ?lang). The Atlas opens that card and turns the map to it (a country-only place waits for the borders). Every card ends with its permanent link; a click copies it. deploy_site.sh copies the d/ and e/ folders. These links must survive the Supabase move: keep the numbers and the domain.
- **Order of the big steps** (Marko, 16 Dec): nomenclature and the neutral h-codes first, then the Supabase move with the final codes (accounts, voting, submissions from Chinese observers). No hurry for the move.

## The Show slider (16 Dec 2026)
- Under Show, one slider whose meaning follows the button. **Live map**: days back, stops 1–10, 15, 20, 25, 30, 45, 60, 90 (beyond that the From/To year selectors). A display is in the window when its date, or end date, is at or after today minus N days ("1 day" = yesterday and today; times are often unknown, so no hours). The window is exact: an empty one says "nothing in the last N days; the latest display is from …". The page starts at the shortest stop holding at least 10 displays (`LIVE_START_MIN`; an automatic camera or an episode counts as one), so the slider always shows the real window. **Latest additions**: how many, stops 5–30 by 5, then 40, 50; default 20. **All displays**: no slider.
- The setting goes into the address (?days=7, ?latest=10), so a link shares that view. A permanent link to a display or episode outside the current Live map switches the map to All displays, so its dot is there.
- Possible later: a moving window with a play button (a 10-day window stepping through a season).

## The Log: same display entered twice, and the earlier display keeps the first (17 Dec 2026)
- **Duplicate warning** (Log page; since 18 Dec the box stands above the Save bar, outside the scrolling form, so it is always in view; a global `[hidden] { display: none !important }` keeps the empty warning and note boxes from showing as empty strips): another display of the same day (a day either way when both are at night; date ranges compared) that is within 150 km, or in the same country when either has no coordinates, or has the same observer at any distance ("unknown" and "several observers" don't count). Sun and moon displays at one place are never paired; members of the same episode are not warned about. "Open it" opens the other entry; "Not the same display" keeps the pair in the record's `distinct` field so the warning doesn't come back. It never blocks saving.
- **Firsts precedence on save**: for one halo, in one country (national first) or anywhere (world first), an earlier display that has the same first *for certain* takes the flag off later displays (written to them at once, with `updated`), and a later display being saved loses a flag an earlier display holds for certain. Uncertain earlier firsts don't take flags (a run of equivocal firsts before the unequivocal one); same-date displays are left alone; an earlier display that has the halo for certain but without the flag only gets a note. Notes appear above the Save bar. First use: Sevilla 2017 (45) took the 9° column arcs A and B from Sogamoso 2025 (43) (applied by hand, as 45 was saved before the rule existed).

## Rarity score: Marko's first principles (17 Dec 2026, not built; after the h-codes)
- A score from halo values only (no style points: brightness, completeness, duration). Each halo has a value; a display's score is a sum. Values will be experimented with and stay adjustable with observing trends.
- It must always send the right message: never punish a kind of display (spotlight displays get no reduction, even though they give many rare halos easily; they take effort: "high cloud displays happen to you, you happen to spotlight displays"). Reward perseverance: following a display to its end, chasing all night.
- Two kinds of rarity: rare anywhere (e.g. the multi-scattering 44° tangent arc, seen once: Finland 24 Jun 2014, Vesa Vauhkonen) scores higher than rare-by-access (flip Tape arcs from below-horizon lamps), but access-limited halos still score enough to motivate the effort. Bottlinger's rings and elliptical halos: rare mostly because you must fly or look at the right cloud; they rarely come with other halos, so they score above their "size", more with more rings, and a combination (ellipse + Bottlinger's, still unseen) would score much higher.
- Open questions: one-moment score vs score over time (and over the route in a chase); scores per individual rather than per display, with teams allowed (people who agree to work as one team, or several teams competing, e.g. three cars).
- Fits the data already kept: each documentation item has its own observers (several names = a team) and its own halo list (shows), so individual and team scores can come from items, if the shows lists are filled; maxsim already holds the richest moment's count. Uncertain halos would count zero, an either/or group its lower-valued member.

## Night displays: the double date (17 Dec 2026)
- Tradition (Marko): a night display always carries a double date, the evening's and the morning's, however short the display, so the date alone says which night (and that it was at night). All night displays in the Log are double-dated.
- In the Log, a night light source (moon, planet/star, fireball, lamp) with no end date fills the end date in as the next day, marked automatic; it goes again if the light becomes the sun; typing an end date takes over (several nights). A readout under the date row says "Night of 27/28 November 2026" (or "Nights from … to …"), so a morning date typed by mistake shows at once; a night display left with a single date says so there. The build lists night displays with a single date.

## Search and cards (17 Dec 2026)
- The map and the list follow the search as it is typed; the cards wait for Enter (or the phone keyboard's search key, enterkeyhint="search"). On Enter, 3 or fewer results (`SEARCH_OPEN`; an episode whose places are all found counts as one and opens as the episode card) open as cards. The list header always offers "open it as a card" / "open these N as cards" (at most 20, `SEARCH_MAX`, in list order) while the found cards aren't all open. Only cards a search opened are closed, by the next Enter or by clearing the box; cards the visitor opened stay. Up to 24 cards can be open (`CARD_MAX`). A shaded row in the list is a display whose card is open.

## Country names (18 Dec)

The Log, the build and the Atlas now agree on country names. The Log's places/countries.json (kept in the repo as
displays/places/countries.json: English names and a few common variants, mapped to ISO codes) is the list. The Log warns
under the Country field when a name isn't on it, suggests the nearest names (edit distance), and repeats the warning by the
Save bar after saving. It also warns about the few places on the list that have no outline on the Atlas map (French Guiana,
Réunion, Svalbard and so on), where a display needs coordinates. The build takes every name on that list for the flags, and
gives each country-only display its ISO numeric code (`bid`, from viewer/iso_numeric.json, made with pycountry), which
the Atlas uses to find the outline when the name differs from the map's (Natural Earth writes "Dominican Rep." and so on).

## Picture permissions (23 Dec)

Marko took every photo without permission ("perm": "no") off the Log; the Atlas shows only photos with permission.
Simulations and drawings stay whatever their permission field says (e.g. display 44's francyele162_sim.png).
Runnan Lin's Vancouver camera images are all permitted. The build clears data/disp/ on every run and the site
branch keeps no history, so a picture taken off the Log leaves the site with the next deploy.

## Map clicks on merged dots (24 Dec)

A dot holding up to three displays (OPEN_DIRECT = 3, the same number a search opens) opens their cards straight away
when clicked, whether they are at one place or at places that stay merged at the deepest zoom. With more, a click at
one place pins the pop-up of hexagons, and at several places it zooms in, or at the deepest zoom opens the place card.
Marko: "go with the three rule for now and change as needed".

## "More on this display" and phones (24 Dec)

The card's "source" links and its "More from this day/night" line are now one line, "More on this display"
(Spanish "Más sobre este despliegue"): a single link is the phrase itself; otherwise the documentation links are named
by their observers (the site, e.g. x.com, when unknown) and the Log's other links follow with their labels. Marko chose
the phrase because the links are often not original sources, and kept both Log fields (documentation entries carry
credit, picture, permission and halos; the other-links box is uncredited).
On small screens the map is drawn at a fraction of its desktop size; the display marks now keep their desktop size on
screen (dScr in dScale), so hexagons no longer turn into blobs on phones. Marko doesn't use a phone: check phone views here.

## Deleting a display (28 Dec)

When a display is deleted in the Log, its first flags (national and world) move to the earliest other display in the
same country (or anywhere, for a world first) that has the halo for certain (firstsOnDelete); where only an uncertain or
either/or one has it, or none, a note by the Save bar says so. Display 8 (Guadalajara, Mexico, 2026-10-29) was deleted:
it was the Madrid display, claimed for Guadalajara. Its national firsts (helic arc, lower infralat Tape) had nowhere to
go: no other Mexican display has those halos.

## The map follows the search (30 Dec)

Enter in the search box also moves the map (mapToSearch): displays found → the map fits them (at most zoom 8). None
found → the words are looked up as a place (geoFind): the longest run of words that names a country (the Log's names
plus the browser's English and Spanish names; outline from the borders, its main part only: featBox), a city of over
15,000 people (GeoNames via geonamescache, with Latin-script alternate names such as Ciudad de México, Helsingfors) or a
state or region (the Log's place list); among equally long runs a country wins, then a place the other words narrow
down ("Paris, Texas", "Paris France"), then the biggest. A city or region gets a red pin with its name until the search
is cleared. Nothing found: the map stays. Single words count only if the search did not read them as a year, light or
cloud. Place files: viewer/geo/<letter>.json from viewer/geo_build.py (pip install geonamescache), copied to data/geo by
build_page.py and fetched only when needed. Credits line names GeoNames and countries-states-cities.

## Larger copies of pictures (31 Dec)

A picture ticked "Larger copy" in the Log (item field `big`: true) also gets data/disp/<id>-<n>-L.jpg, at most 1600 px
on the longer side (never enlarged), JPEG quality 85: for book pages and drawings with small lettering, not for photos
(halos are diffuse and read well small). On the card such a picture has a magnifier mark and opens the larger copy over
the page (lightbox: credit, place and date, the documentation link; Escape, × or a click beside it closes); pictures
without one still open their documentation link. The map pop-up always uses the small picture.

## Cache (31 Dec)

GitHub Pages lets browsers keep files for about 10 minutes, and a browser could run the new page on old display data
(Marko's Firefox showed no magnifier until Ctrl+F5). build_page.py now puts a fingerprint of data/displays.js into its
link (`data/displays.js?v=<sha1[:10]>`, placeholder __DISPV__ in the template), so a fresh page always gets its data.
The page itself and the pictures can still be up to 10 minutes old in a browser that visited just before a publish.

## Stand-in names; repeated links (1 Jan)

"unknown", "several observers" and "many observers" are stand-ins, not names (OBS_VAGUE in the template, NOBODY in the
Log's duplicate check): shown in italics and translated (desconocido, varios/muchos observadores), never counted as a
person or merged into one observer group. On the "More on this display" line an extra link from the Log's other-links box
that repeats a documentation link is left out. Marko prefers to check the Log entries first: publish only on his word.
