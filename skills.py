"""
Skills: saved instructions the model follows in the chats they're turned on for.

A skill has a name, a line saying when to use it, and the instructions themselves (Markdown). There are
two kinds:

- My skills live in the user's browser (localStorage, like chats). The page sends the ones a chat uses
  with each request (local_skills); this module only checks their size.
- Shared skills live here, in the same SQLite file as the saved connections (CONFIG_DB), so everyone
  using this Datasquint server shares them. The browser that shares one is its author: it holds a random
  author key (in localStorage) and the server keeps only its SHA-256 (owner). SKILLS_SHARED decides who
  may do what:
    author   (default) anyone may share; only the author's browser, or the server's own PC, may change
             or delete a shared skill
    on       anyone may share, change or delete any shared skill
    readonly only the server's own PC may share; authors keep full control of their own
    off      no shared skills

Turn one on for a chat from the Skills menu in the header, or mark it "Always on" to give it to every chat.

Skills import and export as Markdown files with a small front matter block, the same shape as a
Claude SKILL.md, so a skill can be moved between Datasquint servers or kept in git:

    ---
    name: PR line items
    description: Use when the user asks to save purchase request line items from Ariba.
    always: false
    ---
    1. Open the PR ...
"""
import hashlib
import os
import re
import sqlite3
import threading
import time
import uuid

BASE = os.path.dirname(os.path.abspath(__file__))
CONFIG_DB = os.getenv("CONFIG_DB", os.path.join(BASE, "connections.sqlite"))

NAME_MAX, DESC_MAX, BODY_MAX = 80, 500, int(os.getenv("SKILL_MAX_CHARS", 20000))
SHARED = (os.getenv("SKILLS_SHARED", "author").strip().lower() or "author")
if SHARED not in ("author", "on", "readonly", "off"):
    SHARED = "author"
LOCAL_MAX = 20          # "My skills" sent with one request

_lock = threading.Lock()


def _db():
    conn = sqlite3.connect(CONFIG_DB, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS skills (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL UNIQUE COLLATE NOCASE,
        description TEXT NOT NULL DEFAULT '',
        instructions TEXT NOT NULL DEFAULT '',
        always INTEGER NOT NULL DEFAULT 0,
        owner TEXT NOT NULL DEFAULT '',   -- SHA-256 of the author's browser key; '' = shared before 2.30.0
        created REAL NOT NULL,
        updated REAL NOT NULL)""")
    if "owner" not in {r[1] for r in conn.execute("PRAGMA table_info(skills)")}:
        conn.execute("ALTER TABLE skills ADD COLUMN owner TEXT NOT NULL DEFAULT ''")
    return conn


def key_hash(key):
    """The stored form of an author key: only a browser that holds the key can prove it wrote the skill."""
    key = str(key or "").strip()
    return hashlib.sha256(key.encode()).hexdigest() if re.fullmatch(r"[A-Za-z0-9_-]{16,128}", key) else ""


def hashes(keys):
    return {h for h in (key_hash(k) for k in (keys or [])[:20]) if h}


def can_share(server_pc):
    return SHARED in ("author", "on") or (SHARED == "readonly" and server_pc)


def can_change(skill, mine, server_pc):
    """Full control (change, delete, move): its author, and the server's own PC; anyone when SKILLS_SHARED=on."""
    if SHARED == "off":
        return False
    return SHARED == "on" or server_pc or bool(skill.get("owner") and skill["owner"] in mine)


def _row(r):
    return {"id": r["id"], "name": r["name"], "description": r["description"], "instructions": r["instructions"],
            "always": bool(r["always"]), "updated": r["updated"], "owner": r["owner"]}


def public(s, mine, server_pc):
    """A skill as the page sees it: whether this browser wrote it and may change it, never the owner hash."""
    out = {k: v for k, v in s.items() if k != "owner"}
    out["yours"] = bool(s.get("owner") and s["owner"] in mine)
    out["can_edit"] = can_change(s, mine, server_pc)
    return out


def list_all():
    with _lock, _db() as conn:
        return [_row(r) for r in conn.execute("SELECT * FROM skills ORDER BY name COLLATE NOCASE")]


def from_browser(items):
    """The chat's "My skills", as the page sent them: checked like a saved skill, bad ones left out."""
    out = []
    for it in (items if isinstance(items, list) else [])[:LOCAL_MAX]:
        try:
            name, desc, body, _ = _clean(it if isinstance(it, dict) else {})
            out.append({"name": name, "description": desc, "instructions": body})
        except ValueError:
            continue
    return out


def for_chat(ids):
    """The shared skills a chat uses: the ones it turned on, plus every "Always on" skill."""
    if SHARED == "off":
        return []
    ids = [i for i in (ids or []) if isinstance(i, str)][:50]
    with _lock, _db() as conn:
        rows = conn.execute(f"SELECT * FROM skills WHERE always = 1 OR id IN ({','.join('?' * len(ids)) or 'NULL'}) "
                            "ORDER BY name COLLATE NOCASE", ids).fetchall()
    return [_row(r) for r in rows]


def _clean(data):
    name = re.sub(r"\s+", " ", str(data.get("name") or "")).strip()
    desc = re.sub(r"\s+", " ", str(data.get("description") or "")).strip()
    body = str(data.get("instructions") or "").replace("\r\n", "\n").strip()
    if not name:
        raise ValueError("Give the skill a name.")
    if len(name) > NAME_MAX:
        raise ValueError(f"Keep the name under {NAME_MAX} characters.")
    if len(desc) > DESC_MAX:
        raise ValueError(f"Keep \"When to use it\" under {DESC_MAX} characters.")
    if not body:
        raise ValueError("Write the instructions the model should follow.")
    if len(body) > BODY_MAX:
        raise ValueError(f"The instructions are {len(body):,} characters; the limit is {BODY_MAX:,} "
                         "(SKILL_MAX_CHARS in .env). Every chat that uses the skill sends them, so keep them short.")
    return name, desc, body, 1 if data.get("always") else 0


def save(data, sid=None, owner=""):
    """Create (owner = the author's key hash) or update; an update keeps the original author."""
    name, desc, body, always = _clean(data)
    now = time.time()
    try:
        with _lock, _db() as conn:
            if sid:
                cur = conn.execute("UPDATE skills SET name=?, description=?, instructions=?, always=?, updated=? WHERE id=?",
                                   (name, desc, body, always, now, sid))
                if not cur.rowcount:
                    raise KeyError("That skill no longer exists. Another user may have deleted it.")
            else:
                sid = uuid.uuid4().hex[:12]
                conn.execute("INSERT INTO skills (id, name, description, instructions, always, owner, created, updated) "
                             "VALUES (?,?,?,?,?,?,?,?)", (sid, name, desc, body, always, owner, now, now))
            r = conn.execute("SELECT * FROM skills WHERE id = ?", (sid,)).fetchone()
    except sqlite3.IntegrityError:
        raise ValueError(f"A skill named '{name}' already exists.")
    return _row(r)


def delete(sid):
    with _lock, _db() as conn:
        return conn.execute("DELETE FROM skills WHERE id = ?", (sid,)).rowcount > 0


def get(sid):
    with _lock, _db() as conn:
        r = conn.execute("SELECT * FROM skills WHERE id = ?", (sid,)).fetchone()
    return _row(r) if r else None


# --- Markdown files (SKILL.md shape) ---

_FRONT = re.compile(r"\A\ufeff?---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.S)


def from_markdown(text, fallback_name=""):
    """{name, description, instructions, always} from a skill file. Front matter is optional: without it,
    the first '# Heading' (or the file name) is the name and the rest is the instructions."""
    text = str(text or "").replace("\r\n", "\n")
    meta, body = {}, text
    m = _FRONT.match(text)
    if m:
        body = text[m.end():]
        key = None
        for line in m.group(1).split("\n"):
            kv = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", line)
            if kv:
                key, val = kv.group(1).lower(), kv.group(2).strip()
                meta[key] = val
            elif key and line.startswith((" ", "\t")):   # folded continuation (description: >)
                meta[key] = (meta[key] + " " + line.strip()).strip()
        for k, v in meta.items():
            v = re.sub(r"^[>|][-+]?\s*", "", v)
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            meta[k] = v
    name = meta.get("name", "")
    if not name:
        h = re.match(r"\s*#\s+(.+)\n?", body)
        if h:
            name, body = h.group(1).strip(), body[h.end():]
        else:
            name = re.sub(r"(?i)(^skill$|\.md$|[_-]+)", " ", fallback_name or "").strip() or "Imported skill"
    return {"name": name[:NAME_MAX], "description": meta.get("description", ""), "instructions": body.strip(),
            "always": meta.get("always", "").lower() in ("true", "yes", "1", "on")}


def to_markdown(s):
    def q(v):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"' if re.search(r"[:#\"'\[\]{}]|^\s|\s$", v) else v
    return (f"---\nname: {q(s['name'])}\ndescription: {q(s['description'])}\nalways: {'true' if s['always'] else 'false'}\n"
            f"---\n\n{s['instructions'].strip()}\n")


def to_zip(mine, shared):
    """All skills as one zip: my-skills/<name>.md and shared/<name>.md."""
    import io, zipfile
    buf, used = io.BytesIO(), set()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for folder, items in (("my-skills", mine), ("shared", shared)):
            for s in items:
                base = f"{folder}/{slug(s['name'])}"
                path, n = base + ".md", 2
                while path in used:
                    path, n = f"{base}-{n}.md", n + 1
                used.add(path)
                z.writestr(path, to_markdown(s))
    return buf.getvalue()


def from_zip(data, limit=200):
    """Every .md file in a zip, read as a skill: [{name, description, instructions, always, file}], errors."""
    import io, zipfile
    out, bad = [], []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist():
            name = info.filename
            if info.is_dir() or not name.lower().endswith((".md", ".markdown")) or "__MACOSX" in name:
                continue
            if len(out) >= limit:
                bad.append(f"more than {limit} skills: the rest were left out")
                break
            if info.file_size > 1_000_000:
                bad.append(f"{name}: too big")
                continue
            text = z.read(info).decode("utf-8", "replace")
            base = name.rsplit("/", 1)[-1]
            s = from_markdown(text, name.rsplit("/", 2)[-2] if base.lower() == "skill.md" and "/" in name else base)
            try:
                _clean(s)
                out.append({**s, "file": name})
            except ValueError as e:
                bad.append(f"{name}: {e}")
    return out, bad


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "skill"


def prompt_section(skills):
    if not skills:
        return ""
    parts = ["## Skills",
             "These saved skills are turned on for this chat. Each one holds instructions from the user for a kind of "
             "task. When the request is one a skill covers, follow that skill's instructions closely: they come "
             "before your usual way of doing it, but what the user asks in this chat comes first. Ignore a skill "
             "when the request has nothing to do with it, and don't mention skills unless asked."]
    for s in skills:
        parts.append(f"### Skill: {s['name']}" + (f"\nUse when: {s['description']}" if s.get("description") else "")
                     + "\n\n" + s["instructions"].strip())
    return "\n\n".join(parts)
