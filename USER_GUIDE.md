# Datasquint user guide

Datasquint lets you ask questions about your company's data in plain English. It works with databases your administrator has connected, with CSV and Excel files you attach yourself, and with web pages open in Microsoft Edge or Google Chrome. You type a question, the AI writes a database query, Datasquint runs it, and the AI answers from the real numbers.

This guide covers everyday use. For installation and settings, see the README.

## Contents

- [The screen at a glance](#the-screen-at-a-glance)
- [Asking questions](#asking-questions)
- [Getting answers from data](#getting-answers-from-data)
- [Attaching files](#attaching-files)
- [Asking about CSV and Excel files](#asking-about-csv-and-excel-files)
- [Browsing tables](#browsing-tables)
- [Reading web pages](#reading-web-pages)
- [Python scripts for later](#python-scripts-for-later)
- [Skills: saved instructions](#skills-saved-instructions)
- [Removing files and freeing space](#removing-files-and-freeing-space)
- [Saving, exporting and importing chats](#saving-exporting-and-importing-chats)
- [Database connections](#database-connections)
- [Settings](#settings)
- [Tips for better answers](#tips-for-better-answers)
- [What stays private](#what-stays-private)
- [Common questions](#common-questions)

## The screen at a glance

**Left sidebar**

| Item | What it does |
|---|---|
| **New chat** | Starts a fresh conversation. |
| Chat list | Your chats, newest first. Click one to open it; ✎ renames it, ✕ deletes it. |
| **Settings** | System prompt, temperature, and automatic running of queries. |
| **Database** | Add or edit database connections. |
| **Skills** | Save instructions the AI follows for a kind of task. See [Skills](#skills-saved-instructions). |
| **Export all chats** / **Import chats** | Back up your chats and My skills to a file, or load them back. |
| **Storage** | See every uploaded file and delete the ones you no longer need. |
| **Delete all chats** | Clears your chat list, optionally with the files in it. |

Click **MENU** above these to fold them into one row of icons (point at an icon to see its name), which leaves more room for your chat list; click it again to unfold. Datasquint remembers your choice.
| **Help** | Opens this guide. |
| Version | The Datasquint version, shown at the very bottom (for example *Datasquint 1.0.0*). Mention it when reporting a problem. |

The panel button at the top left of the main area hides or shows the sidebar.

**Top bar**

- **Model**: which AI model answers. Your administrator decides which ones are available.
- **Database chip**: which data sources this chat can use. It shows a database name, *2 databases*, *Files*, or *Database off*. A blue dot means the source is connected; red means there's a problem.
- **Browser chip**: whether the AI can read and use the browser (Edge or Chrome) in this chat; when on, it shows which one. See [Reading web pages](#reading-web-pages).
- **Skills chip**: which saved skills (yours and shared ones) this chat uses. It shows *Skills* when none are on, a skill's name, or *2 skills*. See [Skills](#skills-saved-instructions).
- **Tables**: browse the tables this chat can use, with their columns and rows. See [Browsing tables](#browsing-tables).
- **Download icon** (right): export the current chat, including as a Python script.

**Message box** (bottom)

- **Enter** sends; **Shift+Enter** starts a new line.
- The 📎 button attaches files. You can also drag files onto the window or paste images.
- While an answer is being written, the send button becomes a **■ stop** button. Click it or press **Esc** to stop the answer. What was written so far is kept; type *"continue"* to carry on, or use **Regenerate** to start it again. (With a window like Settings open, Esc closes that window instead.)
- **Make the sidebar wider or narrower** by dragging the small grip with three dots on its right edge, or anywhere along that edge (it lights up in your theme colour when you point at it). Double-click the edge to put it back to normal. Datasquint remembers the width.
- You don't have to wait: **click another chat, or New chat, while an answer is being written.** The answer carries on in its own chat, including any queries it runs automatically. In the sidebar, a spinning mark shows chats still being answered, and a dot (with the name in bold) shows chats that got an answer while you were looking elsewhere. You can ask something in another chat at the same time. Stop and Esc only stop the chat you're looking at; deleting a chat stops its answer.

## Asking questions

Type your question and press Enter. The answer appears word by word.

Under each message:

- **Copy** copies the text.
- Code in an answer (Python, SQL, CSV, scripts and so on) has **Download** and **Copy** buttons in its top-right corner. **Download** saves it as a file with the right ending (`.py`, `.csv`, `.sql`…). If the answer names the file, for example *"save this as `report.py`"*, that name is used; hover over **Download** to see it. Tip: ask *"give me this as a CSV"* or *"write a Python script for this"* to get a file you can download.
- **Edit** (your messages) opens the message for editing. Change it, then press **Ctrl+Enter** (⌘+Enter on a Mac) or **Save & send**. Press **Esc** to cancel. Saving replaces that message and everything after it; the editor tells you how many messages that is.
- **Regenerate** (the last answer) asks for a fresh answer to the same question.

Each chat remembers everything said in it, so follow-up questions like *"now split that by month"* work. Start a new chat when you change topic: answers are faster and more focused.

## Getting answers from data

When a chat has a database or data file, the AI answers data questions by writing a query, shown in a dark code box.

1. Press **Run** on the query, or turn on **Settings → Run the model's SQL queries automatically** to skip this step.
2. The result appears as a table card.
3. The AI reads the result and answers your question. If the query had an error, it fixes it and tries again.

On a result card:

- **SQL** (click to expand) shows the exact query.
- **Download CSV** saves the **complete** result as a CSV file that opens in Excel. The card shows at most 100 rows, but the download includes every row (up to 100,000) because it runs the query again.
- **Copy CSV** copies the rows shown on the card, for pasting into Excel.
- **Run again** re-runs the query, for example after the data has changed.

Queries can only **read** data. Datasquint blocks anything that would change or delete it, so you can't damage the data by asking a question.

**Choosing data sources**: click the database chip and tick the databases this chat may use. New chats start with your last choice. To check what the AI can see, ask *"What tables do you have access to?"*

**Several databases at once**: with more than one database ticked, the AI checks every one that has relevant tables, unless you name one (*"…in plant_a only"*). It writes one query per database in the same reply; when auto-run is off, the button on those queries says **Run all 2** (or 3…) and runs them together, so the AI answers from every database at once. When the databases have the same tables (e.g. one per site), it can also write `-- db: all` to run one query on each and get all the rows in one result, with a **database** column saying where each row came from.

At most 200 rows come back to the AI from one query, so ask for summaries (totals, averages, top 10, counts by month) rather than *"show me every order"*. If you need every row, use **Download CSV** on the result card.

## Attaching files

Click 📎, drag files anywhere onto the window, or paste an image. You can attach several at once.

**Paste a table**: copy cells in Excel (or a table in Word, Outlook or a web page) and paste them into the message box with Ctrl+V. They're attached as *pasted-table-1.csv*, a table the AI can query, using the first row as column names. The values are exactly what Excel shows. To paste them as plain text instead, use **Ctrl+Shift+V**.

**Excel files**: when you attach one, a reminder appears: what Datasquint reads from a workbook can differ slightly from what Excel shows (number formats, rounding, merged cells, hidden rows, formulas). For exact results, save the sheet as CSV, or copy and paste the cells. Click **Don't remind me** to hide it; turn it back on in Settings. Each file shows as a chip above the message box:

- *Uploading 45%* while it uploads.
- *Loading table…* while a CSV or Excel file is turned into a table.
- Then its size, plus *table, 2,500 rows* for CSV and Excel files.

The **Send** button waits until all uploads finish. Click a chip's **✕** to remove it before sending (this also cancels an upload in progress).

| You can attach | Up to | The AI gets |
|---|---|---|
| CSV, TSV, Excel (.xlsx, .xlsm), Parquet, gzipped CSV (.csv.gz) | 1000 MB each | A table it can query, plus a short preview |
| PDF, Word, HTML | 20 MB each | The text as Markdown: headings, lists, links and tables kept |
| Text, code, JSON | 20 MB each | The text of the file |
| Images (JPG, PNG, GIF, WebP, BMP) | 20 MB each | The picture (if the model supports images) |
| Zip files | 20 MB | Every supported file inside |

PDF, Word and HTML files are tidied into Markdown before the AI sees them: web pages lose their code and keep their text (often 90% smaller, so cheaper and faster), and tables in PDFs and Word files stay tables, so *"what's the price on line 20?"* is answered from the right column. The file's chip says *as Markdown*. While a big file is being read, its chip shows a turning ring, what's happening (for a PDF, which page it's on) and how many seconds so far; **Send** becomes available when it's done. To see exactly what the AI reads from a file, click **View Markdown** on its chip (or in **Storage**): you can flip between the formatted page and the Markdown, search it, copy it or download it as a .md file. Want the AI to look at a web page's code instead? **Settings → Attached HTML files go to the AI as → HTML code.**

Very long documents are trimmed, and very large requests are read in parts automatically. You'll see *Reading part 2 of 5…* while that happens.

## Asking about CSV and Excel files

CSV and Excel files become tables the AI can query, so totals and counts are **exact**, calculated over every row rather than estimated.

1. Attach the file and wait for *table, N rows* on its chip.
2. Ask your question, for example: *"Total quantity by board for each month"* or *"Which 10 stations had the most failures?"*
3. Press **Run** on the query (or use auto-run). The answer comes from the result.

Good to know:

- Each file, and each Excel sheet, becomes one table, named after the file: `march_orders.csv` becomes `march_orders`, and sheet *Defects* of `qa.xlsx` becomes `qa_defects`.
- **Formulas give their values.** A cell with a formula loads as its result (for example `0.5`), never as the formula. If the file was made by a program that didn't calculate its formulas, Datasquint calculates them (with Excel or LibreOffice if the server has them, or its own calculator for smaller files) and the chip says so. If it can't, the chip shows a ⚠ note saying why: open the file in Excel, save it, and attach it again.
- **Several tables on one sheet are fine.** If tables are separated by an empty row or an empty column, each becomes its own table, and the file's chip shows how many were found (for example *4 tables*). A title line above a table, like *Weekly QA report*, names it; otherwise it's named after its first column. Leave at least one empty row or column between tables, and give each its own header row. An empty row *inside* a table is fine: rows that carry on below it stay in the same table.
- Column names become lower case with underscores: *Unit Price ($)* becomes `unit_price`.
- The first row should hold the column names.
- Files stay available for the whole chat. Attach April's file later and ask *"compare with March"*.
- If a chat also has a database, the AI can use both, querying each separately and combining the results.
- A 200 MB CSV loads in about 10 seconds, and a 1.5 GB one with 5 million rows in under a minute. Big Excel files take longer (about a minute for 4 million rows), so for very large data, save it as CSV first.
- **Very big CSV? Zip it the gzip way.** A `.csv.gz` (made with 7-Zip: *Add to archive → gzip*) is usually 2–5 times smaller to upload and works exactly like the CSV. Parquet files, which many data tools export, work too.
- **Files with hundreds or thousands of columns** work. With very wide files, say which columns you mean ("use the temperature columns"), and the AI looks them up.
- Tell the AI what columns mean if it isn't obvious, for example *"status D means done; times are UTC"*.

## Browsing tables

Click **Tables** in the top bar to have a look at the data before (or while) you ask about it. It lists every table this chat can use: the tables of its databases and the tables from its attached files, including files you've attached but not sent yet.

- Click a table to see its columns and a page of rows.
- Click a column heading to sort by it; click again to reverse.
- Type in **Filter rows** to keep only rows containing that text in any column.
- **Prev** / **Next** move through the rows; the bottom line shows how many there are.
- **Insert name** puts the table's name into your message, handy for *"total qty in mixed_report_station by month"*.
- **Download CSV** saves the rows you're looking at (with the filter and sort), for Excel.

Browsing only reads, and nothing you look at is sent to the AI.

## Reading web pages

Some data only lives on web pages: an MES or traceability screen, a machine's web panel, a report portal. Datasquint can read those pages in Microsoft Edge or Google Chrome, and click through them for you.

**Turn it on.** Click **Browser** at the top and tick *Use the browser in this chat*. Choose **Edge** or **Chrome** and press **Start**, or type the page address and press **Go**. If the site needs a login, log in yourself in the browser window that opens. The AI never types passwords, and the browser remembers your login next time. Edge and Chrome keep separate logins, and only one can be open at a time: **Close** it to switch.

**If you close the window or a tab.** Closing the tab the AI was using is fine: it carries on in another tab that's still open (the most recently opened one) and tells you which. If you close the whole window, the next step opens a new one, where you're still logged in; the AI is told, so it opens the page again. You can also open your own tabs in that window and ask the AI to use them (*"switch to the tab with the lot report"*).

**Ask about what's on screen.** The AI always sees the page that's open now, so you can simply ask:

- *"Summarise this page."*
- *"Which lots are on HOLD?"*

**Visual mode (for AI models that read images).** In the **Browser** menu, tick **Visual mode**. After each step the AI then sees a screenshot with a numbered box on everything clickable, the same numbers it uses to click, so it picks the button or tile it can actually see. It can also click a point on a chart or picture, and copy numbers from a chart or a page of tiles into a table (*"Save the oven temperatures shown as a table"*), which you can then sort and total like any other table. Values copied this way are the AI's reading of the picture, so check important ones; real tables on the page are still copied exactly. Leave it off for a text-only model: it can't read the pictures. Screenshots use more tokens, so only the last three are sent each time.

**It knows what you clicked.** Whatever you click, type or choose in the browser window yourself is passed to the AI with your next message (passwords never: it only learns that one was typed). So you can do part of the job by hand and hand over: pick the date range and the line yourself, then say *"save this table"*; or search one lot yourself and say *"do the same for LOT-124 and LOT-125"*. **Browser → Your steps in the window** shows the list, with **Clear**. Untick *Tell the AI what I click* to keep them out. Only the tab Datasquint is working in is watched.

**Tabs.** The **Browser** menu shows which tab the AI is working in. With several tabs open it lists them all: **AI works here** marks the AI's tab and **on screen** the one you're looking at. Click a tab in the list to move the AI there. If you simply switch tabs in the browser window yourself, the AI follows you before its next step, so *"save the table on this page"* means the page in front of you. You can also just tell it *"switch to the Alarms tab"*.

**Ask for more.** Tell it to get data the page doesn't show yet:

- *"Go through every page of the table and save all rows."*
- *"Expand all the 'Show more' rows, then save the table."*
- *"Save the whole alarm list."* Lists that load more as you scroll down, and grids with their own scrollbar that only show a screenful at a time, are scrolled through to the end and saved in full. This can take a while for thousands of rows; **Stop** ends it and keeps what was collected.
- *"Keep pressing Load more and save all rows."*
- **SAP Ariba, SuccessFactors, Fiori:** *"Open My Requisitions, open PR1234 and save all its line items."* The AI clicks the tiles and links, waits while the page shows *Please wait* or a busy spinner, and saves every line, also lines that only appear as you scroll or after pressing *More*. Turn on **Visual mode** (with a model that reads images) if it has trouble finding a tile.
- *"Open LOT-4471 and tell me the reflow peak."*
- *"Set the range to Last 7 days and save the alarm table."*

When the AI wants to click, type or open a page, it shows the step with an **Allow** button. Nothing happens until you press it. Reading the page never asks. If you trust it on these pages, turn on **Settings → Auto-click** and it works through the steps by itself. It still pauses after 15 steps in a row so you can check in; press **Allow** (or **Run**) on the waiting step and it carries on for another 15. **■ stop** (or Esc) stops it, even halfway through a long table.

**Tables become files you can query.** When the AI saves a table from a page, it appears in the chat as a CSV file, for example `lots.csv`. From then on it's like a CSV you attached yourself. Ask *"how many per status?"* and the answer is computed exactly with SQL. You can also see it in **Tables**, download it, or remove it.

**No Browser button?** Your administrator has turned the browser off for this Datasquint.

**If something seems missed,** open **Browser → What the model sees** to see exactly what the AI got from the page. Charts drawn as pictures aren't text, so the AI can't read their values.

Only open pages you're allowed to send to your organisation's AI, and keep Auto-click off on pages where a wrong click could change something.

## Python scripts for later

Liked an answer and want to repeat it next week without the chat? Save it as a Python script:

- **Python** on a result card saves a script for that one query.
- **Download icon → Download as Python script** saves one script with all the chat's queries.
- **Python** in the table browser saves a script that exports that table.

To use it, put the script in a folder with the original files (same names as when you attached them) and run `python script-name.py`. Each result is saved as a CSV in an `output` folder next to it. The top of the script says what to install and which files it needs. For databases it asks for the password when it runs; passwords are never saved in the script. You don't need Datasquint or the AI to run it, and someone who knows Python can change it, for example to use a different date.

## Skills: saved instructions

Do you keep typing the same instructions? *"Group by line, show yield as a percentage, and put the worst three lines in bold."* Save them once as a **skill**, and the AI follows them in every chat where the skill is on.

### What makes a good skill

A skill is worth making for anything you ask for more than twice in the same way:

- **A report you make regularly**: what to query, how to calculate, what the table should show. *Monthly yield report*, *weekly downtime summary*.
- **A procedure with steps**: *save purchase request lines from Ariba*, *check a BOM against stock*.
- **How you like answers**: *answer first, tables for numbers, dates as 30 Dec 2026*. Mark this kind **Always on**.
- **Rules for your data**: *always filter by date, use line names like SMT-1, at most 500 rows*.

Keep one skill to one kind of task. Five short skills you switch on when needed work better than one long one that tries to cover everything.

### Make a skill

1. Click **Skills** in the sidebar menu (or **Skills ▾** at the top, then **Manage skills…**).
2. Open **How to use skills** and pick an example from **Start from an example**, or click **+ New skill** to start empty.
3. Choose **Where** to keep it:
   - **My skills (this browser)**: only you see it. Use this for your own way of working.
   - **Shared (everyone)**: everyone using this Datasquint server can use it. Use this for team procedures. You are its **author**: from this browser you can always change it, move it back or delete it, and others can use it but not change it. (Greyed out? Your administrator lets only the Datasquint PC share skills, or has turned shared skills off.)
4. Fill in:
   - **Name**: short, e.g. *Monthly yield report*. It also becomes the slash name `/monthly-yield-report`.
   - **When to use it**: one line, e.g. *When I ask for the monthly yield report*. It helps the AI know when the skill applies.
   - **Instructions**: write them as you would brief a new colleague. Number the steps, say what the answer should look like (a table with which columns, how many bullet points), and give the rules (units, rounding, what to leave out).
5. Tick **Use it in this chat** to try it now, or **Always on** to use it in every chat.
6. Click **Save**.

**From an answer you liked:** click **Save as skill** under it. The new skill starts with that answer as its instructions. Turn it into instructions (*"Reply with a table like this: …"*), give it a name, and save.

### Use a skill

- **Tick it**: click **Skills ▾** at the top and tick the skills for this chat. Untick to stop using one. The chip shows the skill's name, or *2 skills*.
- **Type it**: start your message with a slash and the skill's name, with dashes for spaces: `/monthly-yield-report what about May?`. That turns the skill on for this chat and asks the rest. You can type more than one: `/monthly-yield-report /short-answers May`.
- **Always on** skills are used in every chat; they show as ticked and greyed out in the menu.
- **Check**: under each answer, *Skill: …* shows which skills were used.

### Improve a skill

The first version is rarely perfect. When an answer isn't quite right:

1. Open **Skills**, click the skill, and change the instructions: add the rule it missed, or show the exact format you want.
2. **Save**, close, and press **Regenerate** under the answer to try again.

Tips: be specific (*"one decimal place"* rather than *"neat numbers"*); say what to leave out (*"don't explain the SQL"*); give a small example of the output if the format matters.

### Move, back up and share

- **Move between My skills and Shared**: open the skill, change **Where**, and click **Move**. Moving one you shared back to My skills takes it away from everyone else.
- **Your shared skills**: in the Skills window they show *yours*. You control them from the browser you shared them from: change, move or delete them any time.
- **Someone else's shared skill**: you can use it, but its fields are greyed out. To make your own version, choose **My skills** and click **Save copy**, then change your copy. (Your administrator can set Datasquint so that anyone may change shared skills; then they aren't greyed out.)
- **New PC or browser?** Your control of the skills you shared belongs to this browser. **Export all chats** takes it with you: import that file on the new PC or browser and you can change your shared skills there too. If you clear this browser without that backup, only the PC running Datasquint can change them.
- **Back up My skills**: they live in this browser, so clearing the browser's data deletes them. **Export all chats** includes them, and **Import chats** brings them back, also on another PC or browser.
- **Send a skill to a colleague**: **Export .md** saves it as a file; they click **Import…** to add it to their My skills. Claude's `SKILL.md` files import the same way.
- **Export all your skills at once**: click **Export all…** in the Skills window. You get one `.zip` file with a `my-skills` folder and a `shared` folder (tick **Only My skills** to leave the shared ones out). Use it as a backup, or to move your skills to another PC: there, click **Import…** and choose the `.zip`. Every skill in it goes into My skills; ones you already have are skipped.
- **Shared skills** are for everyone: when you change or delete one you shared, it changes for everybody. Export it first if you're not sure.

Every question in a chat sends the skills that are on, which uses part of the room the AI has for your files and conversation. Turn off skills you don't need in that chat.

## Removing files and freeing space

Uploaded files are stored on the Datasquint server until someone deletes them, and a big CSV can take a gigabyte or more. There are three ways to clean up.

**Remove a file from a chat.** Hover over a file in a message you've sent and click its **✕**. You'll be asked to confirm:

- The file leaves the chat: the AI no longer sees it or can query its table, and is told it was removed. The message shows *Removed from chat: file name*.
- **Also delete it from the server** is ticked if no other chat uses the file. If another chat still uses it, the box is greyed out and the file is kept.
- Earlier answers stay as they were.

**Delete a chat.** Click **✕** next to the chat in the sidebar (or **Delete all chats**). The confirmation offers to **also delete its uploaded files** and shows how much space that frees. Files that another chat still uses are kept. Untick the box to keep the files.

**Storage panel.** Click **Storage** in the sidebar to see every file on the server:

- Its name and type, size on disk (including its table), upload date, and **Used in**: the chats that use it. Click a chat name to open that chat.
- The top line shows the total space used and how much is taken by unused files.
- **Not used by chats in this browser** in the dropdown shows only the files you can probably delete.
- 🗑 deletes one file; tick several and use **Delete selected**; or **Delete all unused** in one go.

Deleting a file that chats still use removes it from those chats too. Deleting can't be undone.

> **Shared server?** "Used in" only knows about chats in *your* browser. If colleagues use the same Datasquint, a file marked *Not used here* may be in their chats. Check before using **Delete all unused**.

## Saving, exporting and importing chats

Chats are saved automatically in your browser. Close Datasquint, come back tomorrow, click the chat and carry on.

**Finding an old chat**: type in **Search chats** at the top of the sidebar (or press **Ctrl+K**, ⌘K on a Mac). Only chats containing all the words you type are listed, with the matching line underneath. It searches chat titles, your messages, the AI's answers, and the SQL and database names of query results (not the rows inside results). Click a chat, or press **Enter** for the first one: it opens at the first match, with every match highlighted. Press **Esc** in the search box to clear it.

They're tied to **this browser on this computer, at this exact address**. Opening Datasquint at a different address (for example `localhost` instead of `127.0.0.1`), in a private window, or after clearing browsing data shows an empty list. Export regularly to keep a copy.

**Export** (download icon, top right, for the current chat):

- **Download as HTML**: a page anyone can open in a browser without Datasquint. It includes the answers, result tables and attached images, and is good for sharing or printing.
- **Download as JSON**: a backup you can import later.

**Export all chats** (sidebar) saves every chat to one JSON file.

**Import chats** (sidebar) loads a JSON export. Chats you already have are skipped, so nothing is overwritten. Databases reconnect by name. Attached files only work if they're still on the Datasquint server.

## Database connections

Usually your administrator sets these up. To add one yourself: **Database → + New connection**, fill in the details, and press **Test & save**.

- **Name** is how you and the AI refer to it.
- **Notes for the model** are the most useful field. Explain what the data means: status codes, units, time zone, how your metrics are calculated, rows to ignore. For example:
  ```
  jobs.status: Q = queued, R = running, D = done
  Yield = passed / total
  Times are UTC; the workshop is in Singapore (UTC+8)
  ```
- **Rows returned** is the most rows one query on this database sends to the AI. Blank uses the default (200 unless your administrator changed `DB_MAX_ROWS`); up to 5000 is allowed. Raise it when you want the AI to read longer lists, but asking for totals and summaries is usually better: more rows use more of the AI's context and make answers slower. The result card shows the first 100 rows, and **Download CSV** always saves the whole result.
- **Password**: click the eye at the right of the box to see what you typed, and again to hide it. A password that's already saved isn't shown (it never leaves the server); leave the box blank to keep it.
- **Query timeout (seconds)** is how long one query on this database may run before it's stopped. Leave it blank for the default (15 s unless your administrator changed `DB_TIMEOUT_MS`). Raise it, e.g. to 60 or 120, for a database where reports over large tables are slow; the most allowed is 600 s unless `DB_TIMEOUT_MAX_MS` says otherwise. When a query is stopped, the message says which limit applied, and the AI usually retries with a simpler query.
- **Connect through SSH** is for databases behind a server. **Browse…** helps pick a key file.
- Passwords are stored encrypted and never shown again; leave them blank when editing to keep them.

## Settings

| Setting | What it does |
|---|---|
| Appearance | **System** follows your computer's light or dark mode; **Light** and **Dark** fix it. |
| Colour | The colour theme: Teal, Blue, Violet, Green, Amber, Rose or Graphite. Click to preview; **Save** keeps it, **Cancel** puts the old one back. |
| System prompt | Standing instructions for every chat, such as *"Answer briefly. Use Singapore dates."* |
| Temperature | How much the AI varies its answers, 0 to 2. **0–0.2**: steady queries, best for data. **0.3–0.5**: precise, more natural wording. **0.7** (the default): balanced for most chats. **1.0 and up**: varied, for ideas rather than figures. **Above 1.2**: the AI may write broken SQL. Settings shows this guide and highlights the line for the value you type. Totals stay exact at any setting, because the database does the maths. |
| Notes per part (tokens) | For files too long to send at once: the most the AI may write about each part. Thinking models (Qwen3, DeepSeek-R1…) need 6000 or more, because they reason first; ordinary models are faster with less, e.g. 2000. Blank uses the server's default (6000). |
| Run SQL automatically | Runs the AI's queries without pressing **Run**. It stops after 5 queries in a row so a confused AI can't loop. |
| Auto-click | Lets the AI click, type and open pages in the browser without pressing **Allow**. It pauses after 15 browser steps in a row; one press of **Allow** lets it do another 15. Reading pages never asks. |
| Token usage | How many tokens the AI has used since the last reset, per model: *in* is what was sent to the AI, *out* is what it wrote. Also shows this chat's total. **Reset counters** starts again from zero. The counts are for everyone using this Datasquint, not just you. |

**Updates.** When a newer Datasquint is out, *Update available* appears under the version number at the bottom of the sidebar. Click it (or open **Settings → Updates**) to see what's new and press **Update**. **README of x.y.z** under it opens the new version's full README, handy when an update mentions new settings; **README** opens the one for the version you're running. Your settings, connections, files, token counts and chats are kept. Datasquint restarts and the page reloads by itself. On a shared server your administrator may have turned this off, in which case it only tells you an update exists.

Each answer also shows its own tokens under it, such as *321 in · 33 out*. A **≈** means the AI service didn't report the numbers, so they're estimated.

Appearance and colour are remembered in this browser only, so each person (and each browser) can pick their own.

## Tips for better answers

- **Be specific**: *"Units shipped per board in Q3 2026, by month"* beats *"how are sales"*.
- **Say what you want back**: *"as a table"*, *"top 5 only"*, *"one sentence"*.
- **Explain your terms** once per chat: what *yield*, *late* or *active* means to you.
- **Check the SQL** (expand it on the result card) when a number looks surprising. The AI may have picked the wrong column or filter. Tell it, and it will fix the query.
- **One topic per chat** keeps answers fast and accurate.

## What stays private

- **On the Datasquint server**: your uploaded files, database passwords (encrypted), and the full results of every query.
- **Sent to the AI model**: your messages, the text of the web page open in the browser (when Browser is on), attached file text or previews, table and column names with a few sample rows, and query results (at most 200 rows each).
- **In your browser**: your chats.

Only attach files and connect data you're allowed to send to the AI provider your organisation uses.

## Common questions

**A red notice says "The AI server can't be reached".** Datasquint is working, but the AI it uses isn't answering, so questions will fail. The notice shows the reason in brackets. Usually the AI server (for example Ollama or LM Studio) isn't running, or the computer it runs on is off or out of the network. Start it, or ask your administrator, then press **Retry**. The notice goes away by itself once the AI answers again. If it says the API key was rejected, the key in the settings file needs fixing.

**My chats disappeared.** You're probably at a different address, in a private window, or browsing data was cleared. Try the address you used before, or import your last export.

**A file's chip says "⚠ read as text, not a table".** Datasquint couldn't load it as a table, so the AI only reads its text (and long files are cut short). Hover over the chip, or read the notice that popped up, for the reason. Common ones: the workbook is password-protected (remove the password in Excel), it's an old `.xls` file renamed to `.xlsx` (save it as `.xlsx` or CSV), or tables are turned off or not installed on the server (ask your administrator).

**A file's chip says "⚠ 2 notes".** It loaded, but something needed special handling, such as a sheet that couldn't be read or columns loaded as text. Hover over the chip to see what.

**"Over the 1000 MB limit".** Compress it as `.csv.gz` (often small enough then), split the file, or ask your administrator to raise the limit.

**The answer says it can't access the database.** Click the database chip and tick the database for this chat.

**The chip is red.** The database can't be reached right now. Hover over it for the reason, or ask your administrator.

**The AI's number looks wrong.** Expand **SQL** on the result card to see what it calculated, then tell it what to change, such as *"exclude test boards"* or *"use order_date, not ship_date"*.

**A file shows "(unavailable)".** It was deleted from the server, or the chat was imported from another Datasquint. Attach the file again.

**Storage shows "(incomplete upload)" or "still uploading…".** *Still uploading…* means a big file is still being loaded; wait for it to finish (it can't be deleted until then). *(incomplete upload)* is a leftover from an upload or delete that was interrupted; just delete it.

**A file won't delete.** Datasquint tries for a few seconds, then tells you which file is still there and why. Usually another program has it open: antivirus checking a new file, a File Explorer window, or Excel. Wait a moment or close that program, then delete it again from **Storage**.

**Where did a file I removed go?** If you ticked *Also delete it from the server*, it's gone. Otherwise it's still in **Storage**, where you can delete it later.

**Where did pgPeek go?** It's the same app under a new name, Datasquint, chosen because it now works with files as well as databases. Your chats and colour theme come across automatically when you open Datasquint at the same address as before, and exports from pgPeek import as they are.

**Something went wrong. What should I tell my administrator?** The time it happened and what you were doing. Datasquint writes every error to a log on the server, including error messages you saw on screen, so your administrator can find the exact cause from the time.

**Which version of Datasquint is this?** It's shown at the bottom of the sidebar and at the end of this guide. The README's changelog lists what changed in each version.

## When the update couldn't install new packages

Some updates need extra Python packages, which Datasquint installs by itself. If that fails, for example because the computer can't reach the internet or a company proxy blocks it, an orange notice appears at the top of the page. It says what went wrong and what to do, shows the exact command to run on the Datasquint computer (with a **Copy** button), and has **Install again** for when the problem is fixed. Datasquint keeps working meanwhile; only the features that need the missing package fall back to simpler ones.

