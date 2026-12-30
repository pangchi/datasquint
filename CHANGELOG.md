# Changelog

All notable changes to Datasquint (called pgPeek up to 1.4.0). Versions follow `MAJOR.MINOR.PATCH`:

- **PATCH** (1.0.**1**) for fixes,
- **MINOR** (1.**1**.0) for new features,
- **MAJOR** (**2**.0.0) for changes that break existing setups, such as settings, saved data or the API.

The version is set in `version.py`. It's shown at the bottom of the sidebar and on the Help page, returned by `/api/version`, and recorded in chat exports.

## 2.30.1 — 2026-12-30

### Added
- **Read the README from Settings → Updates.** **README** opens the README of the version you're running as a web page, and when an update is available, **README of x.y.z** opens the new version's README from GitHub, so you can read about new settings before updating. Links to the user guide open it in the app; links to other files open them on GitHub.

## 2.30.0 — 2026-12-30

### Added
- **Authors control the skills they share.** The browser that shares a skill is its author: from that browser you can change it, move it back to My skills, or delete it, and the Skills window marks it *yours*. Others can use it but not change it; **Save copy** puts their own version in My skills. Each browser has a random author key; the server keeps only its SHA-256. **Export all chats** includes the key and **Import chats** adds it, so you keep control on a new PC or browser. The PC running Datasquint can always change any shared skill.

### Changed
- **`SKILLS_SHARED` now defaults to `author`**: anyone may share, only the author (or the PC running Datasquint) may change or delete. `on` keeps 2.29.0's behaviour, where anyone may change any shared skill. With `readonly`, only that PC may share, and authors keep control of their own. Skills shared with 2.29.0 have no author: change them from the PC running Datasquint, or set `SKILLS_SHARED=on`.

## 2.29.0 — 2026-12-30

### Added
- **Skills: saved instructions the model follows.** Give a skill a name, a line saying when to use it, and the instructions (a report format, the steps of a procedure, how answers should be written). Turn skills on per chat from the new **Skills ▾** chip in the header, by starting a message with `/skill-name`, or mark one **Always on** for every chat. **Save as skill** under a reply starts one from that reply. Under each reply, *Skill: …* shows which were sent.
- **My skills and Shared skills.** My skills are kept in the browser, private to you; **Export all chats** includes them and **Import chats** restores them. Shared skills are kept on the server in `connections.sqlite` for everyone using it. Change **Where** on a skill to move it (or copy a shared skill you can't change). New setting `SKILLS_SHARED`: `on` (anyone may change shared skills, default), `readonly` (only from the PC running Datasquint), `off`.
- **How to use skills**, in the Skills dialog: three steps, where each kind is kept, and four examples to start from (monthly yield report, short answers, document summary, SQL house rules). A full section in the user guide covers writing, using, improving and sharing skills.
- Skills import and export as Markdown files (a Claude `SKILL.md` imports as is). **Export all…** downloads every skill as one `.zip` (folders `my-skills/` and `shared/`, or only My skills), and **Import…** takes that `.zip` back, adding to My skills and skipping ones already there. New setting `SKILL_MAX_CHARS` (20,000).

### Fixed
- README said an empty part's retry goes up to 16,000 tokens; since 2.28.5 it is 32,000.

## 2.28.5 — 2026-12-29

### Added
- **Why a part returned no notes, and the fix when there is one.** Under an answer with missing parts, a note now says whether the model ran out of room (`finish_reason: length`, usually reasoning) or stopped with nothing. Out of room: it suggests a bigger **Notes per part** (half as much again as the most it was given, e.g. 12,000 after 2,000 and a retry at 8,000) and offers **Use 12,000 tokens and ask again**, which changes the setting and regenerates the answer. Otherwise it says a bigger setting won't help and what to check on the AI server. The retry with more room now goes up to 32,000 tokens (was 16,000).

## 2.28.4 — 2026-12-29

### Added
- **Settings → Notes per part (tokens)**: how much the AI may write about each part when a long file is read in parts (500–32,000, per browser; blank = `PART_NOTE_TOKENS` on the server, 6000). Sent with each request; the missing-part notice now points here.

### Fixed
- Follow-up questions about a large file attached earlier in the chat lost the file: since 2.26.1 the oldest messages were left out to fit, including the one with the file. When the chat carries attached documents, they're read in parts again instead; leaving out old turns is kept for long browsing and query sessions.

## 2.28.3 — 2026-12-29

### Added
- **View Markdown**: on an attachment (before sending, in the chat, and in **Storage**), opens exactly what the AI receives from the file, as a formatted **Preview** or the **Markdown** source, with **Find**, **Copy** and **Download .md**, and its size in characters and about how many tokens. Other text attachments get **View text**. Offline (no Markdown libraries) it shows the source only, never raw HTML. `GET /files/<id>/text`.

### Changed
- `PART_NOTE_TOKENS` defaults to **6000** (was 2000), leaving room for thinking models' reasoning when long files are read in parts.

## 2.28.2 — 2026-12-29

### Fixed
- **"The notes from part 2 of 3 were empty"**: a long file read in parts could lose a part when the model returned no notes, typically a thinking model whose reasoning used up the reply length (`PART_NOTE_TOKENS`). An empty part is now asked for again with four times the room (up to 16,000 tokens), then read in two halves; `<think>` reasoning is stripped from notes; an empty merge keeps the original notes. If a part still gives nothing, the answer says which part is missing and the page shows a notice.

### Added
- **Notice when Python packages are missing or installing them failed.** After an update whose `pip install` failed (kept across the restart), or whenever a package in `requirements.txt` isn't installed, a notice at the top of the page says why in plain words (network, proxy, certificates, permissions, unsupported Python, build tools, disk), shows the exact command for this server with **Copy**, offers **Install again** (runs pip and reports back), and shows pip's errors on request. Startup prints the same. `GET /api/packages`, `POST /api/packages/install`, `POST /api/packages/dismiss`.

## 2.28.1 — 2026-12-29

### Changed
- **PDFs convert in a fraction of a second.** A new PyMuPDF converter (default) keeps headings, reading order and tables drawn with lines, at a few milliseconds a page: a 180-page report took 0.4 s instead of about 37 s with pymupdf4llm. `PDF_CONVERTER=pymupdf4llm` still uses pymupdf4llm (finds tables without lines too), now ten pages at a time.

### Added
- **"Please wait" on attachments.** While the server works on a file, its chip shows a turning ring, what it's doing (*Converting PDF to Markdown · page 41 of 180*, *Loading as an SQL table*, *Reading the zip archive · file 6 of 20*, …) and the seconds so far; after 20 s it adds *please wait*. **Send** stays disabled meanwhile, with a tooltip saying why. New `GET /api/upload/progress/<token>`.

## 2.28.0 — 2026-12-29

### Added
- **HTML, PDF and Word attachments are sent to the AI as Markdown** (new `docconvert.py`): fewer tokens, and structure the model can use.
  - **HTML**: scripts, styles, embedded images, hidden parts and form controls removed; `markdownify` + BeautifulSoup convert the rest (a built-in converter when they're missing). A typical page shrinks 80–99%. **Settings → Attached HTML files go to the AI as** can keep the raw code instead, for questions about the page itself; `HTML_ATTACHMENTS` sets the default.
  - **PDF**: `pymupdf4llm` (when installed) keeps tables and headings and drops page headers/footers, without OCR; otherwise `pypdf`, now also without repeated first/last lines and page numbers. `[Page N]` markers kept. `PDF_CONVERTER`.
  - **Word**: read in document order, so tables appear where they are in the text instead of at the end; headings, lists, bold and italics kept; merged cells shown once.
  - Attachment chips say *as Markdown* (HTML: how much smaller); the tooltip gives the converter and sizes; the model is told the file was converted.
- `requirements.txt`: `pymupdf4llm`, `markdownify`, `beautifulsoup4` (all optional).

## 2.27.2 — 2026-12-08

### Added
- **Eye button in password boxes** (database password, SSH password, key passphrase): shows what you typed, click again to hide. It hides again when the dialog closes or another connection is opened. A saved password is still never sent to the page, so it stays shown as *Saved – leave blank to keep*.

## 2.27.1 — 2026-12-07

### Changed
- **The sidebar's bottom menu folds up.** Click **MENU** to fold Database, Storage, Export/Import, Delete all, Settings and Help into one row of icons (names in tooltips), giving the chat list more room; click again to unfold. Remembered per browser.

## 2.27.0 — 2026-11-24

### Added
- **SAP Ariba, SuccessFactors and Fiori pages.** Line items that only load as you scroll, or after *More*, were missing; tiles inside components couldn't be clicked.
  - Layout tables (Ariba's nested page tables) are no longer listed as tables, so the data tables inside them are; single-row layout strips are skipped too.
  - A header row kept in its own table just above the data (Ariba line items, fixed-header grids) is joined to the data.
  - Virtual tables moved by a separate thin scrollbar (SAP UI5 `sap.ui.table`) are scrolled by that scrollbar; the box with the most to scroll is used.
  - `extract_table` presses "More [20/45]" / "Show more" / "Load more" controls under a table until all rows are in (UI5 growing lists), and says how often.
  - Busy indicators (UI5 busy overlays, Ariba's *Please wait*, `aria-busy`, spinners) are waited out after every step; `BUSY_MAX_MS` ignores a spinner on a still page.
  - Shadow DOM (UI5 Web Components): tables, rows and cells inside components are found.
  - `{"action": "scroll", "direction": "end"}` scrolls until nothing more loads, for lists of cards.
  - The model is told the usual flow for these apps.

### Fixed
- On GitHub, `templates/index.html` was still the 2.24.0 page and the 2.25.0 page had been uploaded as `index (1).html` at the top level (Browser tabs list missing). It's back in `templates/`.
- Leftover files removed from the package: an old copy of the page at the top level (`index.html`, about 2.11, unused), a test log (`off`), and `download`, which is restored to its real name `.gitignore` so `.env` and `secret.key` are kept out of git again.

## 2.26.1 — 2026-11-19

### Fixed
- **"Token limit exceeded" after lazy loading a large table** (or any long browsing or query session). Every step's result, with its table preview, stayed in the conversation, so it soon outgrew the model's context; past `MAX_SEND_CHARS` it was even split into parts, which doesn't suit a step-by-step session.
  - Only the last `TOOL_RESULTS_KEPT` (4) browser and query results are sent in full. Older ones are shortened to their first lines, without table previews or screenshots; the extracted tables stay available as SQL tables.
  - The rows shown to the model per extracted table are capped at `BROWSER_RESULT_CHARS` (6000 characters), long cells cut at 200; the CSV keeps everything.
  - When the conversation is still too long, the oldest messages are left out (the model is told) instead of splitting into parts; splitting stays for large files in the latest message.
  - If the model still reports its context exceeded, the request is retried once at half the size, with a notice suggesting the right `MAX_SEND_CHARS` (about 3 × the model's context in tokens).

## 2.26.0 — 2026-11-19

### Added
- **Lazy-loading tables.** `extract_table` now gets every row of tables that load as you scroll: infinite-scroll lists (scrolls to the end, waiting for each batch) and virtual grids such as ag-Grid or MUI DataGrid (scrolls the grid's own scrollbar from the top and collects rows as they pass, by row number, joining pinned-column parts, sorted). Detected automatically (`"scroll": "auto"`; `true`/`false` to force), stoppable with **Stop**. `LAZY_TABLES`, `LAZY_MAX_SCROLLS`.
- `scroll` with `"table": N` scrolls a table's own scrollbar; with `"id": N, "inside": true`, the list holding element N.

### Fixed
- `paginate` on a **"Load more"** button saved earlier rows again on every click; it now keeps only the new rows.

### Changed
- The model is told that lists showing "Loading…" may still be filling, and to wait or scroll before concluding something isn't there.

## 2.25.0 — 2026-11-17

### Added
- **Current tab and tab switching.** The Browser menu and chip show which tab the AI works in (*tab 2 of 3*). With several tabs, the menu lists them, marking **AI works here** and **on screen**; clicking one makes the AI work there and brings it to the front. The model gets the list of open tabs with every message.
- **Follows the tab you bring to the front** (`FOLLOW_ACTIVE_TAB`, default on): before its next step the AI moves to it and is told so. Steps you take there are tracked too.
- `GET /api/browser/tabs`, `POST /api/browser/tab`.

## 2.24.0 — 2026-11-17

### Added
- **The user's own browser steps are tracked.** Clicks, typing, dropdown choices, Enter and page changes the user makes in the browser window by hand are recorded (passwords never) and given to the model with each message, with element ids and pages, so *"save this table"* or *"do what I just did for LOT-124"* work. The model's own steps are excluded. **Browser → Your steps in the window** lists them live, with **Clear** and a *Tell the AI what I click* switch. Covers the tab Datasquint works in (not other tabs or frames). `TRACK_CLICKS`, `MANUAL_STEPS_SHOWN`, `MANUAL_STEPS_MINUTES`, `TRACK_INTERVAL`; `GET /api/browser/manual`, `POST /api/browser/manual/clear`.

## 2.23.0 — 2026-11-17

### Added
- **Visual mode** for the browser (Browser menu; for AI models that read images; default from `VISION`). After every step the model gets a screenshot with a numbered box on each clickable element in view, using the same ids as the page text, plus a list of them with their positions, so it clicks what it sees.
  - `click_at` clicks a point of the screenshot: for charts, canvases, maps and icons with no id.
  - `save_table` saves values the model read from the screen (charts, tiles, pictures of tables) as a CSV attached to the chat, so SQL can use them. The result says they were read, not extracted.
  - Only the last `SCREENSHOTS_KEPT` (3) screenshots are sent with each request; older ones are replaced by a note, to keep token use in check.
- **Clickable-by-cursor elements**: `div`, `span`, tile and row elements that a page makes clickable with its own code (React, Vue, Angular) are detected by their pointer cursor and get ids like buttons, shown as `[12:clickable …]`, in text mode too. `POINTER_CLICKABLES=0` turns this off.
- `SCREENSHOT_MAX_MARKS`, `SAVE_TABLE_MAX_ROWS`.

### Changed
- `screenshot` is now always available (a read action), marked with numbered boxes unless `"marks": false`, and scaled to the page's CSS pixels.

## 2.22.1 — 2026-11-16

### Fixed
- **Browser stuck after its window was closed** (*"The Edge window has been closed, so I can't navigate or click anything"*). If the tab in use is closed, the next action now carries on in the most recently opened tab that's still open. If every window was closed, the next action opens a new window (same profile, so logins are kept). The model is told either way, so it reopens the page and continues.

## 2.22.0 — 2026-11-12

### Added
- **Search chats** at the top of the sidebar (**Ctrl+K** / ⌘K jumps to it). Lists the chats that contain every word typed, with the matching line under each title and the words highlighted. Searches titles, your messages, the AI's replies, and the SQL and database names of query results. Clicking a chat (or **Enter** for the first) opens it at the first match, with all matches highlighted; **Esc** clears the search. Runs in the browser; nothing is sent to the server.

## 2.21.0 — 2026-11-11

### Fixed
- **With several databases ticked, only one was queried.** Pressing **Run** on a query ran just that one, so the AI got one database's result and answered from it. Now, when a reply has several queries (e.g. one per database), the button reads **Run all N** and runs them together, so every result reaches the AI at once. Auto-run already did this.
- The AI is now told that questions are about every selected source unless the user names one, to query each source with relevant tables in the same reply, and to say which source each figure comes from.

### Added
- **`-- db: all`** and **`-- db: name1, name2`** run the same query on several databases (when they share tables, e.g. one per site) and return one result with a `database` column first. Works for Download CSV; the Python script gets one query per database. If one database lacks a table, the error names it.

## 2.20.0 — 2026-11-03

### Added
- **Rows returned per database connection.** *Database → Rows returned*: the most rows one query on that database sends to the AI. Blank uses the default (`DB_MAX_ROWS`, 200). The text budget for each result grows in proportion, so the extra rows really reach the AI. The result card still keeps the first 100, and Download CSV still saves the whole result. Saved connections are upgraded automatically.
- `DB_MAX_ROWS_MAX` (default 5000): the most a connection's own Rows returned may be.
- `FILES_MAX_ROWS` (default: `DB_MAX_ROWS`): rows returned by SQL over attached files.
- The AI is told each source's row limit.

## 2.19.0 — 2026-11-03

### Added
- **Query timeout per database connection.** *Database → Query timeout (seconds)*: how long one query on that database may run before it's stopped. Blank uses the default (`DB_TIMEOUT_MS`, 15 s). Useful when one database has slow reports over large tables and others should stay quick. Applies to the AI's queries, Download CSV, the table browser and schema reads. Saved connections get the new setting automatically (stored in `connections.sqlite`); nothing to do on update.
- `DB_TIMEOUT_MAX_MS` (default 600000, 10 minutes): the most a connection's own timeout may be.
- `DB_CONNECT_TIMEOUT` (default 10 s; was fixed): how long to wait when connecting, for slow VPN or SSH links.
- `FILES_TIMEOUT_MS` (default: `DB_TIMEOUT_MS`): a separate time limit for SQL over attached files.

### Changed
- When a query is stopped for taking too long, the message says which limit applied and how to raise it, instead of PostgreSQL's *canceling statement due to statement timeout*. The AI is told each source's limit, so it keeps queries within it.

## 2.18.1 — 2026-11-03

### Added
- **Temperature guide in Settings.** Under the Temperature box: 0–0.2 steady queries, best for data; 0.3–0.5 precise, more natural wording; 0.7 (the default) balanced for most chats; 1.0 and up varied, for ideas rather than figures; above 1.2 the AI may write broken SQL. The line matching the value you type is highlighted (red above 1.2), with a reminder that totals stay exact at any setting.

## 2.18.0 — 2026-11-02

### Fixed
- **Update checks failed on company networks** with *CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate*. Python used its own list of certificate authorities, which doesn't include the company certificate a network uses to inspect HTTPS, although Windows and the browser trust it. Datasquint now trusts the system's certificate store (Windows, macOS) through the `truststore` package, now in `requirements.txt`. An HTTPS AI server gets the same certificates (the openai library otherwise uses its own list).

### Added
- `CA_BUNDLE`: a file or folder with extra root certificates (your company's), for when the computer itself doesn't trust them. With it, Python 3.13's extra-strict certificate formalities are relaxed as in earlier Python versions (chain, host name and dates are still checked), because older company certificates often miss a field it requires.
- When a certificate isn't trusted, Settings → Updates, the start-up banner and the red notice explain what to do instead of showing Python's error; the AI notice has its own wording for this. Certificate checks are never switched off.
- The start-up banner shows which certificates are trusted.

## 2.17.0 — 2026-11-02

### Added
- **Notice when the AI server can't be reached.** A red notice under the header says so as soon as the page opens, with the server address and the reason (*Connection refused*, *Name or service not known*, *no answer within 5 s*), what to check, and a **Retry** button. It is checked again every 15 s while the server is down (every 2 minutes while it's up) and right after a reply fails, and it disappears by itself, with a short *reachable again* message, when the server answers. A rejected API key gets its own notice.
- Replies that fail for those reasons now say so in plain words (*Can't reach the AI server at … (Connection refused). Check that it's running and that OPENAI_BASE_URL in .env is right.*) instead of *APIConnectionError: Connection error.*
- The start-up banner reports the AI server: *AI server: reachable (…)*, or a warning with the reason. The check runs in the background, so a server that's down doesn't slow the start.
- `GET /api/ai/status`; setting `AI_CHECK_TIMEOUT` (default 5 s). A server that answers but doesn't list its models counts as reachable.

## 2.16.2 — 2026-10-23

### Fixed
- **After the 15-step pause, every browser step needed a click.** Steps in a row were counted back to the last message you typed, so pressing Allow or Run after the pause didn't reset the count, and each following step paused again. A press now starts a new run: it carries on automatically for another 15 steps. The same applied to SQL auto-run after 5 queries in a row, also fixed. The pause notice says how to continue.

### Added
- `BROWSER_MAX_STEPS` (default 15): browser steps in a row before the pause; `0` never pauses. Settings shows the value.

## 2.16.1 — 2026-10-22

### Fixed
- **Update didn't restart on Windows** (*Can't use port 5000 … Only one usage of each socket address*), and the page waited for a Datasquint that never came back. Before starting, Datasquint test-bound its port to give a clear message if something else used it; on Windows that test was stricter than the web server itself, and failed while Windows was still closing the browser's connections to the old process (which can take up to 4 minutes). It now checks whether anything is actually *listening* on the port, so leftover connections don't count, while a second Datasquint or another program on the same port is still reported, with a clearer message. After an update it keeps trying for 30 seconds.
- **The browser Datasquint launched kept running after an update restart**, holding its profile folder, so the browser couldn't be started again until it was closed by hand. The restart now closes it first.

## 2.16.0 — 2026-10-21

### Fixed
- **Wide files were invisible to the model.** When one table's columns and sample rows took more than the 20,000 characters allowed for the file tables, that table was left out entirely: a 600-column CSV loaded fine, but the model was told only "1 more table(s) not shown" and couldn't query it. Every table is now listed. When they don't fit, the detail drops table by table (sample rows, then column types, then, for tables with thousands of columns, the names past the space left), and the model is told how to look columns up with SQL.
- The file preview the model gets with each data file is limited to short lines (it was about 60,000 characters for a 3,000-column CSV).
- **Browser: the model could end up working in an invisible "tab".** With a profile folder, current Chrome starts on its New Tab page, whose footer appears to Selenium as a second window (`chrome://newtab-footer`); depending on which one the driver picked, clicks and reading went to the footer instead of the page. A browser Datasquint launches now opens its own tab and closes the start page, and the footer never counts as a tab (tab count, `tabs`, `switch_tab`). Browsers you attach to are left as they are.
- **Browser left running after Datasquint stopped**, keeping its profile folder in use so the next start failed (*Another Chrome window is using its profile folder*). Stopping Datasquint (Ctrl+C or a service stop) now closes the browser it launched. After an unclean stop, the profile is marked as shut down cleanly before the next start, so the browser doesn't offer to restore the old tabs.

### Added
- **`.csv.gz`, `.tsv.gz` and `.parquet` uploads**, loaded as SQL tables like CSV. Gzipped files are unpacked on the server (up to `MAX_UNCOMPRESSED_MB`, default 10,000 MB) and then handled exactly like a CSV, including Windows-encoded text and several tables in one file; they are typically 2–5 times smaller to upload. Parquet keeps its column types; column names are normalised like CSV ones. Python scripts exported from a chat rebuild these tables from the original files. Other `.gz` files are refused.

### Changed
- **`MAX_TABLE_UPLOAD_MB` defaults to 1000** (was 200). Measured on a 2-core, 8 GB machine: a 1.46 GB, 5-million-row CSV loads in about 40 s (about 50 s as a 680 MB `.csv.gz`), uses about 2.4 GB of memory while loading, and answers GROUP BY queries in under 0.1 s. Behind nginx, raise `client_max_body_size` to match and keep `proxy_read_timeout` at 300 s or more (README → Running in production).
- README: guidance for very large data (memory, disk, `FILES_SQL_MEMORY`, when to use PostgreSQL instead).

## 2.15.0 — 2026-10-21

### Added
- **`BROWSER_ENABLED`** turns the Browser data source on or off for the whole server. It's on by default (`1`), so nothing changes unless you set it. With `BROWSER_ENABLED=0`:
  - the **Browser** chip and the **Auto-click** setting are hidden;
  - selenium isn't loaded and no Edge or Chrome is started;
  - the `/api/browser/*` routes refuse with *The browser is turned off on this server*;
  - chats get no browser instructions, even ones that had Browser on;
  - ```` ```action ```` blocks in replies show as plain code, with no Run or Allow button.
- The start-up banner and log show the browser state, e.g. *Browser (web pages in Edge/Chrome): on, Edge by default*.
- `/api/config` and `/api/browser/status` include `enabled`.

## 2.14.0 — 2026-10-21

### Added
- **Google Chrome** as well as Microsoft Edge for the Browser data source. Pick one in the **Browser** menu before starting; the choice is remembered in this browser, and `BROWSER=edge|chrome` in `.env` sets the default. The model's instructions, the Browser chip and the menu name the browser in use, and a browser the model opens itself (by going to a URL) is the one you picked.
- Each browser keeps its own profile with its own logins: `PROFILE_DIR` (Edge, `./edge-profile`) and `CHROME_PROFILE_DIR` (Chrome, `./chrome-profile`). The two can't share one.
- Chrome settings: `CHROME_DRIVER` (chromedriver, needed offline), `CHROME_BINARY`, `CHROME_PROFILE_DIR`, `CHROME_DEBUGGER` (attach to a Chrome started with `--remote-debugging-port`).
- API: `/api/browser/status` adds `browser`, `browser_name`, `default_browser` and `browsers`; `/api/browser/start`, `/navigate` and `/action` take `browser` (`edge`/`chrome`).

### Changed
- Clearer start-up errors for both browsers: missing or mismatched driver (with the `…_DRIVER` setting to use and the version page to check), browser not installed, profile folder in use (including after Datasquint was stopped while the browser was open), and nothing listening at the debugger address.
- Opening the other browser while one is open is refused with "Close it first".
- The updater keeps the `chrome-profile` folder.

## 2.13.0 — 2026-10-21

### Added
- **Browser data source.** The **Browser** switch in the header lets the model read and use a Microsoft Edge window in that chat, driven by Selenium: internal web pages such as MES screens, equipment HMIs and report portals. Merged in from the separate Pagesquint prototype, which is retired.
  - The page open now (text, numbered clickable elements, tables, frames) is added to the system prompt of every request, so questions about what's on screen need no extra step.
  - The model writes ```` ```action ```` blocks, which work like ```` ```sql ```` blocks: actions that only read the page run straight away, and clicking, typing and opening pages show **Allow** first. **Settings → Auto-click** (or `AUTO_CLICK=1`) runs them without asking. Browser steps pause after 15 in a row.
  - Actions: snapshot, navigate, click, type, select, press, scroll, back, find, extract_table, extract_text, frame, tabs, switch_tab, wait, plus screenshot with `VISION=1`. `paginate` extracts a table from every page by clicking Next, and `click_all` expands every "Show more", each as a single step.
  - **Extracted tables become CSV files attached to the chat**, so they are SQL tables straight away (source `files`). They can be filtered, totalled and joined with other attached files, browsed in **Tables**, downloaded, and listed in **Storage**. Screenshots are attached as images.
  - The Browser menu has Start/Close Edge, open a URL, Screenshot, and **What the model sees**. Edge uses its own profile (`PROFILE_DIR`), so logins persist. The model never types passwords. **Stop** also stops a running `paginate`/`click_all`.
  - Chat export to HTML and JSON and **Import** keep browser steps and the chat's Browser switch.
- New settings: `EDGE_DRIVER`, `EDGE_BINARY`, `PROFILE_DIR`, `HEADLESS`, `START_URL`, `EDGE_DEBUGGER`, `ALLOWED_DOMAINS`, `IGNORE_CERT_ERRORS`, `AUTO_CLICK`, `VISION`, `BROWSER_SNAPSHOT_CHARS`, `BROWSER_RESULT_ROWS`, `TABLE_MAX_ROWS`, `PAGINATE_MAX_PAGES` and others (see README → Configuration). Optional dependency: `selenium`.
- API: `GET /api/browser/status`, `POST /api/browser/start`, `/close`, `/navigate`, `/action`, `/cancel`, `GET /api/browser/screenshot`, `GET /api/browser/page`; `browser: true` in the `/api/chat` body.

### Changed
- The updater keeps the `edge-profile` folder.

## 2.12.0 — 2026-10-17

### Added
- **Updates from GitHub**, on by default. Datasquint checks `pangchi/datasquint` (`main`) at startup and every 6 hours; the sidebar says when an update is available, and **Settings → Updates** shows what's new and installs it: `git pull --ff-only` in a git checkout, otherwise download and copy over, keeping `.env`, secrets, connections, uploads, logs and token counts, with the replaced files backed up in `backups/`. Runs `pip install -r requirements.txt` if it changed, then restarts itself when started with `python app.py` (otherwise asks for a restart) and the page reloads. Settings: `UPDATES` (`on`/`check`/`off`), `UPDATE_REPO`, `UPDATE_BRANCH`, `UPDATE_RAW_URL`, `UPDATE_ZIP_URL`. API: `GET /api/update`, `POST /api/update/install`.

### Fixed
- **Settings in `.env` that were read when Datasquint loads were ignored** unless also set as environment variables: `LOG_FILE`, `LOG_LEVEL`, `LOG_MAX_MB`, `LOG_BACKUPS`, `FILE_TABLES`, `SPLIT_TABLES`, `EXCEL_RECALC` and the other file-table and formula settings, `USAGE_FILE`, and several database/SSH settings. `.env` is now read first, from the folder `app.py` is in, so it also works when Datasquint is started from another folder.
- `POST /api/usage/reset` (and the new install route) only accept JSON requests, so another website can't trigger them through your browser.

## 2.11.0 — 2026-10-17

### Added
- **Token counters.** Each answer shows the tokens it used (*in · out*, over all requests when files are read in parts). **Settings → Token usage** shows totals per model since the last reset, plus the current chat's total, with **Reset counters**. Counts come from the AI service's usage report (`stream_options.include_usage` on streamed replies); services that reject the option are detected once, and services that don't report usage are estimated (≈4 characters per token, marked ≈ and counted separately). Stopped answers count what they used. Kept on the server in `usage.json` (`USAGE_FILE`), shared by everyone using it.
- `GET /api/usage`, `POST /api/usage/reset`; `{"usage": …}` event in the `/api/chat` stream; the token count is added to each reply's log line.
- Settings: `USAGE_FILE`, `STREAM_USAGE` (`auto`/`off`).

## 2.10.1 — 2026-10-16

### Changed
- The sidebar resize edge has a visible grip: a small pill with three dots in the middle of the edge, in the theme's colours, highlighted on hover, while dragging and when focused.

## 2.10.0 — 2026-10-16

### Added
- **Adjustable sidebar width.** Drag the edge between the sidebar and the chat (180–520 px, at most half the window); double-click to reset. Keyboard: Tab to the edge, then ←/→ (Shift for bigger steps), Home to reset. Remembered per browser. Hidden on narrow screens, where the sidebar opens over the chat.

## 2.9.1 — 2026-10-14

### Changed
- Sidebar buttons reordered: Database, Storage, Export all chats, Import chats, Delete all chats, Settings, Help.

## 2.9.0 — 2026-10-13

### Added
- **Paste tables from Excel, Word, Outlook or web pages.** Pasting cells into the message box attaches them as `pasted-table-N.csv`, a table the model can query. Excel's clipboard quoting is handled (line breaks, tabs and quotes inside cells), HTML tables are used when the copied text has no tabs, and numeric columns with thousands separators load as numbers. Ctrl+Shift+V pastes as plain text; text that isn't a table pastes as before.
- **Excel reminder** when attaching .xlsx/.xlsm: values may differ from what Excel shows; CSV (or pasting the cells) is preferred for exact results. Can be hidden, and turned back on in Settings.

## 2.8.0 — 2026-10-12

### Added
- **Switch chats while a reply is being written.** Clicking another chat, **New chat**, or a chat in the Storage panel no longer waits for the reply: it keeps streaming into its own chat, and auto-run queries and the follow-up answer happen there too. Several chats can be answered at the same time.
- Sidebar marks: a spinner on chats with a reply in progress, and a dot with a bold title on chats that finished while you were elsewhere (cleared when you open them).

### Changed
- Stop (■), **Esc**, Run, Run again, Regenerate and Edit act on the chat on screen only. Deleting a chat stops its reply. Removing an attachment or exporting waits only for that chat; importing chats and deleting files in Storage still wait until no reply is in progress.

## 2.7.1 — 2026-10-12

### Fixed
- **Excel cells with line breaks (Alt+Enter) could stop a sheet from loading, or lose text.** A header with a line break, or a cell starting or ending with one, made the sheet fail to load as a table; a blank line inside a cell (two Alt+Enters) was silently removed. Blank rows between tables are now found from the Excel row numbers instead of empty lines in the intermediate CSV, so line breaks inside cells are never touched, and DuckDB retries with its single-threaded reader when quoted line breaks need it. Splitting several tables in one sheet works as before.
- Windows-style line breaks (`\r\n`) inside cells are stored as `\n`, the same with either Excel reader and in Python scripts.

## 2.7.0 — 2026-10-11

### Added
- **Formulas saved without results can be calculated without LibreOffice.** Datasquint now tries, in order: **Microsoft Excel** (Windows, if installed; hidden, macros disabled, in a copy), **LibreOffice**, then a **built-in calculator** (`pycel`) for smaller files: up to 5,000 such formulas, 20 MB and 120 s (`PYCEL_MAX_FORMULAS`, `PYCEL_MAX_MB`, `PYCEL_TIME_LIMIT`). The built-in calculator matched LibreOffice on test workbooks (IF, NA, cross-sheet SUM/AVERAGEIF, errors); formulas using functions it doesn't support stay empty and are reported per sheet.
- The chip says which calculator was used, or why none could; startup lists the calculators found.
- Python scripts embed the same calculation code (`recalc.py`), so they calculate such workbooks the same way.
- `RECALC_ENGINES`, `PYCEL_MAX_FORMULAS`, `PYCEL_MAX_MB`, `PYCEL_TIME_LIMIT` settings; `pycel` and (Windows only) `pywin32` in `requirements.txt`.

## 2.6.0 — 2026-10-11

### Added
- **Excel formulas saved without their results are now handled.** Datasquint always reads formula results, not formula text, but some programs (report exporters, Python libraries) save formulas without results, which used to load silently as empty cells. Uploads are now scanned for this (under a second even for 200 MB workbooks), and:
  - with LibreOffice installed on the server, the formulas are calculated in a copy and the values loaded; the chip notes it;
  - without it, the cells load empty, the chip shows a ⚠ note with the fix (open and save in Excel), and the AI is told those cells are empty.
- Python scripts made from such workbooks calculate them with LibreOffice too, so their tables still match Datasquint's.
- `EXCEL_RECALC` (`auto`/`off`) and `LIBREOFFICE` settings.

## 2.5.0 — 2026-10-11

### Added
- **Esc stops a reply** while it's being written, like the ■ button: the text so far is kept and a notice suggests typing "continue". With a dialog or the message editor open, Esc closes that instead. The stop button's tooltip shows the shortcut.

## 2.4.0 — 2026-10-11

### Added
- **Error log**: `logs/datasquint.log`, rotating at `LOG_MAX_MB` (10 MB) with `LOG_BACKUPS` (5) old files; the path is printed at startup. Each line has the time, level, part of the app and the client and request.
  - ERROR: unexpected errors with full tracebacks (unhandled errors now return a short JSON/text message instead of a server error page), and AI provider failures.
  - WARNING: files not loaded as tables or loaded with notes, failed queries/downloads/previews with their SQL, databases becoming unreachable (logged once per change), failed uploads and deletes, and **browser errors**: JavaScript errors plus every red error message shown to a user.
  - INFO: startup, and one line per upload, query and AI reply, plus file-loader fallbacks.
  - Passwords, API keys, bearer tokens and private keys are masked before writing.
- `LOG_FILE`, `LOG_LEVEL`, `LOG_MAX_MB`, `LOG_BACKUPS` settings; `POST /api/log`; `GET /api/logs` (from the server itself only); `logsetup.py`.

## 2.3.0 — 2026-10-11

### Fixed
- **CSV and Excel files could silently end up as truncated text instead of tables.** Any error while loading (a reader crash on one sheet, DuckDB misreading the format, a very long line) made the whole file fall back to text with no explanation. Now:
  - each Excel sheet is retried with `openpyxl` if `python-calamine` fails on it, and one unreadable sheet no longer stops the others;
  - DuckDB retries with more forgiving settings (lenient parsing, long lines up to 200 MB, every column as text, then skipping malformed lines) before giving up, and the CSVs Datasquint writes from sheets are read with their exact format instead of being guessed;
  - when a file still isn't a table, its chip shows **⚠ read as text, not a table** with the reason (password-protected workbook, `.xls` renamed to `.xlsx`, `FILE_TABLES=0`, DuckDB not installed…) and a notice appears; partial problems show as **⚠ N notes**.
- A sheet starting with a few one-cell lines ("Company XYZ", "Generated on…") no longer produces a junk one-row table; the lines name the table below.
- Blank rows in a one-column sheet are no longer loaded as empty rows.
- The startup port check reported "already in use" for up to a minute after restarting Datasquint (connections still closing). It now behaves like the web server and only refuses a port something is really using.

### Changed
- Excel error cells (`#N/A`, `#DIV/0!`…) load as empty values, and date-times at exactly midnight as dates, whichever Excel reader is used. Python scripts do the same, so their tables match Datasquint's (checked on 33 tables with both readers).
- Python scripts reuse the exact DuckDB settings each table was loaded with.

### Added
- `.xlsm` (macro-enabled) workbooks are accepted and loaded like `.xlsx`; macros are ignored.

## 2.2.0 — 2026-10-11

### Added
- **Table browser** (**Tables** in the top bar): every table the chat can use, from its databases and its attached files (including files not sent yet), with columns and types, row counts, a paged preview, sort by column, row filter, **Insert name**, **Download CSV** and **Python**. Read-only, through the same checks as queries; nothing goes to the AI.
- **Python scripts for offline use**: **Python** on each result card, **Download as Python script** in the export menu (all of a chat's queries), and **Python** in the table browser. The script rebuilds each file's tables from the original files exactly as Datasquint loaded them (same column types, sheets and split tables), connects to PostgreSQL for database queries (password from an environment variable or a prompt, never stored), runs each query and saves the results as CSV. Checked table-for-table against Datasquint on CSV, TSV, Windows-1252, multi-sheet, offset and split-table files.
- Uploads now record where each table sits in its file (Excel rows and columns, or CSV records), so scripts can rebuild split tables.
- `POST /api/tables`, `POST /api/tables/preview`, `POST /api/script`; `scriptgen.py`.

## 2.1.0 — 2026-10-10

### Added
- **Several tables in one sheet or CSV become separate tables.** Blocks separated by blank rows (stacked) or blank columns (side by side) are each loaded as their own table with their own header and column types. Before, they were merged into one misleading table: a second table's header became a data row, or side-by-side tables were glued together row by row.
  - A one-cell title line above a table (e.g. *Weekly QA report*) names it and is no longer mistaken for the header; otherwise tables are named after their first column heading.
  - Blocks that are really one table stay together: rows after a spacing blank row, a repeated header (page breaks), or a lone total line join the table above.
  - The model is told which tables came from the same sheet, and the preview labels each one.
  - Ordinary one-table files are never touched by the splitter and load exactly as before, with no extra time. A file that does hold several tables takes longer to load (about 20 s for 150 MB).
- `SPLIT_TABLES` (default `1`) and `MAX_SPLIT_TABLES` (default `30`) settings.

### Fixed
- A title row at the top of a CSV or sheet no longer becomes the column names (the real header row below it is used).

## 2.0.1 — 2026-10-10

### Changed
- **`PORT` is now in `env.example`** (with `HOST`), so the port is easy to change from 5000. Startup prints the address to open, e.g. ` * Open http://localhost:8080 in your browser`.

### Fixed
- An invalid `PORT` (not a number, or outside 1–65535) stopped with a Python traceback; it now says what's wrong.
- A port already in use now gives a clear message suggesting another `PORT`, instead of a socket error.

## 2.0.0 — 2026-10-10

### Changed
- **Renamed from pgPeek to Datasquint**, since it now works with CSV and Excel files as well as PostgreSQL. The app folder is now `datasquint`, releases are `datasquint-<version>.zip`, and exports are named `datasquint-chats-<date>.json`.

### Action needed
- Unzip into a new `datasquint` folder and copy over `.env`, `connections.sqlite`, `secret.key`, `ssh_known_hosts` and `uploads/` from the `pgpeek` folder. See [Upgrading from pgPeek](README.md#upgrading-from-pgpeek-db-helper-or-flask-chat).

### Carried over automatically
- Chats and the colour theme move from the pgPeek browser storage (`pgpeek.v1`, `pgpeek.theme`) to `datasquint.v1` and `datasquint.theme` on first load, at the same address.
- pgPeek chat exports import unchanged.

## 1.4.0 — 2026-10-10

### Added
- **`FILE_TABLES` switch in `.env`** to allow or disallow loading CSV, TSV and Excel files into DuckDB. `1` (default) keeps today's behaviour: large files up to `MAX_TABLE_UPLOAD_MB` (200 MB) that the model queries with SQL. `0` turns it off: those files are read as text like any other document, limited to `MAX_UPLOAD_MB` (20 MB). Files already loaded as tables are then sent to the model as their first lines only.
- Startup prints whether SQL over files is on, and why if it's off.

## 1.3.0 — 2026-10-09

### Added
- **Colour themes.** Settings → **Appearance**: System (follows the computer's light/dark mode), Light or Dark. **Colour**: Teal (default), Blue, Violet, Green, Amber, Rose or Graphite, each with its own sidebar tint and matching light and dark shades. Choices preview live; Save keeps them, Cancel or Esc reverts. Saved per browser in local storage (`pgpeek.theme`) and applied before the page draws, so there's no flash on load.
- The Help page follows the chosen mode and colour.

### Changed
- Your message bubbles take a light tint of the theme colour.

## 1.2.0 — 2026-10-09

### Changed
- Sidebar items now have icons: Settings (gear), Database (cylinder), Export all chats, Import chats, Storage, Delete all chats (bin) and Help.

## 1.1.1 — 2026-10-09

### Changed
- **`.env.example` is now `env.example`.** Files starting with a dot are hidden on macOS and Linux and can be left out when uploading or copying a folder, so the settings template could go missing from repositories. Setup is now `cp env.example .env`. Existing `.env` files are unaffected.

### Docs
- README notes that `.gitignore` is also a hidden file and how to check it reaches GitHub.

## 1.1.0 — 2026-10-09

### Added
- **Download button on code blocks** in replies, next to Copy (and Run for SQL). Files get the extension of the block's language: `.py`, `.csv`, `.sql`, `.js`, `.json`, `.sh`, `.ps1`, `.html` and about 50 more, `.txt` otherwise. If the reply names the file, either on the block's first line (`# file: report.py`, `-- totals.sql`) or in `code` just above it (*Save this as `summary.csv`*), that name is used; otherwise the chat title, numbered when a reply has several unnamed blocks of the same type. CSV downloads start with a UTF-8 marker so Excel shows accents correctly.
- **Download CSV on query result cards.** It re-runs the card's query (read-only, same checks) and downloads the **full** result, not just the rows shown, up to `DB_EXPORT_MAX_ROWS` (default 100,000), with long text kept in full. If the limit cuts the result off, a message says so. Works for databases and attached files.
- `POST /api/db/export`.

### Changed
- Run, Download and Copy share one toolbar in the corner of code blocks; highlighted code no longer has extra padding.

## 1.0.1 — 2026-10-09

### Fixed
- **Storage: "(incomplete upload)" left behind after Delete all unused.** Deletes used to fail silently: if a file couldn't be removed, the panel said nothing and the half-deleted folder reappeared as *(incomplete upload)*. Deletes now retry for a few seconds (Windows often holds new files open briefly for antivirus or indexing), clear read-only flags, and report anything they still can't remove with the reason and the files left.
- **Deleting an upload while it was still being processed** crashed that upload and could leave a broken folder. Uploads in progress now show in Storage as *still uploading…* and can't be deleted until they finish; **Delete all unused** skips them.
- **Empty leftover folders** (no files at all, older than a minute) are cleaned up automatically when Storage is opened.
- An upload whose folder disappears mid-way now returns a clear error instead of a server error.
- Files that are already gone count as deleted, so Storage no longer keeps showing them.
- The Storage list reloads from the server after deleting, so it always shows what's really there.
- `DELETE /api/files/<id>` returns 409 with the reason when a file can't be deleted.

## 1.0.0 — 2026-10-09

First numbered release. Earlier unnumbered builds were called *flask-chat* and then *DB Helper*.

### Chat
- ChatGPT-style web UI for any OpenAI-compatible API (`OPENAI_BASE_URL`, `OPENAI_API_KEY`, `OPENAI_MODEL` in `.env`), with streaming replies, Stop, model picker, Markdown and code highlighting.
- Inline multi-line editing of sent messages (Ctrl+Enter to resend, Esc to cancel); the message box grows to 40% of the window.
- Chats saved in the browser; export one chat as JSON or as a standalone HTML page, export all chats as JSON, and import with duplicate detection.
- Requests over `MAX_SEND_CHARS` are read in parts and combined automatically.

### Databases
- Multiple saved PostgreSQL connections (SQLite store, passwords and keys encrypted), chosen per chat, with notes for the model.
- Strictly read-only queries: statement allow-list, single prepared statement, read-only transaction, timeout and row cap.
- SSH tunnels with password, key file (with **Browse…** picker), pasted key or agent; host-key checking.
- Run / auto-run of the model's SQL, result cards with Copy CSV and Run again, `-- db: name` routing across several sources.

### Files
- Attach images, PDF, Word, Excel, CSV, JSON, text, code and zip archives (drag, paste or paperclip), with upload progress.
- CSV, TSV and Excel files become SQL tables (DuckDB, read-only sandbox), up to `MAX_TABLE_UPLOAD_MB` (200 MB); the model gets a preview and queries the full data. `python-calamine` for fast Excel loading.
- Remove a file from a sent message, delete chats together with their files, and a **Storage** panel listing every upload with size, date and the chats using it.

### Help
- `USER_GUIDE.md` for everyday users, built into the app under **Help** (`/guide`).

### Fixes and hardening included in this release
- Flask debug mode is now off by default (`FLASK_DEBUG=1` to enable). It had exposed the in-browser debugger and restarted the server whenever a `.zip` was uploaded.
- Excel workbooks with an empty sheet no longer fail to upload.
- Re-importing your own export of a chat with query results no longer creates an "(imported)" duplicate.
- Saving chats reports when browser storage is full instead of failing silently.
