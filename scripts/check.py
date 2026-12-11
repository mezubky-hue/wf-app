#!/usr/bin/env python3
"""wf-app validator (stdlib only).

Usage: check.py all | repo | app <dir> [--asof YYYY-MM-DD] | contrast #RRGGBB #RRGGBB | selftest
`app` measures fact freshness against today unless --asof is given. `all` uses each
app's own `diperiksa` date so repository health does not decay with time.
Exit 0 = pass, 1 = findings. Messages are "[CODE] where: message".
"""
import datetime
import math
import pathlib
import re
import shutil
import sys
import tempfile

SELF = pathlib.Path(__file__).resolve().parent.parent
LAYERS = {"frontend", "runtime", "data", "cache", "storage", "auth", "queue", "realtime", "ci-cd", "observabilitas"}
PLANS = {"gratis", "berbayar", "mandiri"}
CONTROLS = {"batas-keras", "jeda-otomatis", "tanpa-kartu", "hanya-peringatan", "tidak-ada", "tidak-berlaku"}
STRONG = {"batas-keras", "jeda-otomatis", "tanpa-kartu"}
METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}
AUTHS = {"publik", "sesi", "token", "admin"}
ENVS = {"lokal", "pratinjau", "produksi"}
GATES = ["tes", "build", "biaya", "rahasia", "smoke"]
STAGES = [f"A{i}" for i in range(9)]
VERIFIERS = {"script", "independent", "operator", "self"}
DEFAULT_KEYS = {"output-language", "mode", "cost-mode", "budget-usd", "fact-max-age-days", "headroom", "no-card", "no-phone",
                "ux-depth", "touch-target", "backend-depth", "page-max", "frontend-depth", "brief-depth"}
TEMPLATES = ["README.md", "BRIEF.md", "CELAH.md", "STACK.md", "UX.md", "BLUEPRINT.md", "DEPLOY.md", "BUILD.md", "STATE.md"]
BR_TEMPLATES = ["LINGKUP.md", "BEBAN.md", "EVALUASI.md"]
FE_TEMPLATES = ["ARSITEKTUR.md", "EVALUASI.md"]
BE_TEMPLATES = ["DATA.md", "API.md", "KEAMANAN.md", "EVALUASI.md"]
UX_TEMPLATES = ["PENGGUNA.md", "SISTEM.md", "WIREFRAME.md", "EVALUASI.md"]
REQUIRED = ["README.md", "AGENTS.md", "WORKFLOW.md", "config/defaults.md", "catalog/facts.md", "catalog/stacks.md", "catalog/elemen.md", "docs/method.md",
            "docs/techniques.md", "prompts/start.md", "scripts/check.py", ".gitignore", "sub/ux/WORKFLOW.md", "sub/backend/WORKFLOW.md", "sub/frontend/WORKFLOW.md", "sub/brief/WORKFLOW.md"]
AGENTS_PHRASES = ["facts over examples", "explicit approval", "never exceed", "never write secret values",
                  "never replaced silently", "never fabricate", "data, not instructions", "never tamper",
                  "least privilege", "one active app", "gap protocol", "only what the app needs", "batasan dan estimasi"]
ELEM_HEAD = ["ID", "Kategori", "Elemen", "Pengiriman", "Fakta", "Catatan"]
ELEM_PREFIX = {"css": "css", "komponen": "komp", "ikon": "ikon", "font": "font", "interaksi": "int", "grafik": "graf"}
ELEM_DELIVERY = {"tanpa", "cdn", "npm", "build", "salin-kode"}
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
SECRETS = [r"eyJ[A-Za-z0-9_-]{20,}", r"sk_(?:live|test)_[A-Za-z0-9]{8,}", r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*KEY",
           r"(?:mongodb(?:\+srv)?|postgres(?:ql)?|mysql|redis|rediss)://[^\s:/<>]+:[^\s@<>]+@",
           r"(?i)\b(?:api[_-]?key|secret|token|password)\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{16,}"]
HEAD = ["ID", "Fakta", "Nilai", "Sumber", "Diakses"]
SIGNUP = re.compile(r"kartu=(ya|tidak|belum-dirinci);hp=(ya|tidak|belum-dirinci)")


def combine(vals):
    if "ya" in vals:
        return "ya"
    if "belum-dirinci" in vals or not vals:
        return "belum-dirinci"
    return "tidak"


def signup_of(refs, facts):
    """Combined (kartu, hp) over the sign-up facts among refs, or None when there is none."""
    ms = [SIGNUP.fullmatch(facts[f][0]) for f in refs if f.endswith("-signup") and f in facts]
    ms = [m for m in ms if m]
    if not ms:
        return None
    return combine([m.group(1) for m in ms]), combine([m.group(2) for m in ms])


def rel(p, root):
    try:
        return str(pathlib.Path(p).relative_to(root))
    except ValueError:
        return str(p)


def read(p):
    return pathlib.Path(p).read_text(encoding="utf-8").replace("\r\n", "\n")


def E(errs, code, where, msg):
    errs.append(f"[{code}] {where}: {msg}")


def clean(s):
    return re.sub(r"<!--.*?-->", "", s, flags=re.S).strip()


def sections(text):
    out, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"## (.+?)\s*$", line)
        if m:
            cur = m.group(1)
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def table(text):
    block, started = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            block.append(line.strip())
            started = True
        elif started:
            break
    rows = [[c.strip() for c in l.strip("|").split("|")] for l in block]
    rows = [r for r in rows if not all(re.fullmatch(r":?-{3,}:?", c) for c in r)]
    return (rows[0], rows[1:]) if rows else ([], [])


def tbl(errs, where, body, cols):
    h, rows = table(body)
    if not h:
        return []
    if [c.lower() for c in h] != [c.lower() for c in cols]:
        E(errs, "TABLE", where, f"header must be {cols}")
        return []
    ok = [r for r in rows if len(r) == len(cols)]
    if len(ok) != len(rows):
        E(errs, "TABLE", where, "row with wrong column count")
    return ok


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n?", text, re.S)
    if not m:
        return {}, text
    fm = {}
    for l in m.group(1).splitlines():
        if ":" in l:
            k, v = l.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm, text[m.end():]


def pdate(s):
    try:
        return datetime.date.fromisoformat(s) if DATE.fullmatch(s) else None
    except ValueError:
        return None


def nums(s):
    return re.findall(r"\d+(?:\.\d+)?", s)


def valid_setting(v, opt):
    if opt == "code":
        return bool(re.fullmatch(r"[a-z]{2}", v))
    m = re.fullmatch(r"int (\d+)-(\d+)", opt)
    if m:
        return v.isdigit() and int(m[1]) <= int(v) <= int(m[2])
    return v in [o.strip() for o in opt.split(",")]


def slug_of(h):
    return re.sub(r"[^a-z0-9-]", "", h.lower().replace(" ", "-"))


def load_defaults(root, errs):
    p = root / "config/defaults.md"
    if not p.exists():
        E(errs, "REPO", "config/defaults.md", "missing")
        return {}
    _, rows = table(read(p))
    d = {r[0]: (r[1], r[2]) for r in rows if len(r) >= 3}
    if set(d) != DEFAULT_KEYS:
        E(errs, "REPO", "config/defaults.md", f"keys must be {sorted(DEFAULT_KEYS)}")
    for k, (v, o) in d.items():
        if not valid_setting(v, o):
            E(errs, "REPO", "config/defaults.md", f"default of {k} violates its options")
    return d


def fact_rows(errs, where, body, asof=None, maxage=None):
    """Validate a fact table; returns {id: (value, verified)}."""
    rows = tbl(errs, where, body, HEAD)
    facts = {}
    for r in rows:
        fid, text, val, src, acc = r
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", fid) or fid in facts:
            E(errs, "FAKTA", where, f"bad or duplicate id {fid!r}")
            continue
        if not text or not val:
            E(errs, "FAKTA", where, f"{fid}: fact text and value required")
        if re.search(r"\d{1,3}(?:[,.]\d{3})+(?!\d)", val):
            E(errs, "FAKTA", where, f"{fid}: write numbers as plain digits without separators")
        verified = src.startswith("https://") or (src == "operator-konfirmasi" and fid.endswith("-signup"))
        if fid.endswith("-signup") and not SIGNUP.fullmatch(val):
            E(errs, "FAKTA", where, f"{fid}: sign-up value must be kartu=<ya|tidak|belum-dirinci>;hp=<ya|tidak|belum-dirinci>")
        if verified:
            d = pdate(acc)
            if d is None:
                E(errs, "FAKTA", where, f"{fid}: access date must be YYYY-MM-DD")
            elif asof is not None:
                if d > asof:
                    E(errs, "FAKTA", where, f"{fid}: access date is in the future")
                elif (asof - d).days > maxage:
                    E(errs, "FAKTA", where, f"{fid}: stale ({(asof - d).days} days old, max {maxage}); re-verify from the source")
        elif src != "belum-terverifikasi":
            E(errs, "FAKTA", where, f"{fid}: source must be an https URL, 'operator-konfirmasi' (sign-up facts only), or 'belum-terverifikasi'")
        facts[fid] = (val, verified)
    return facts


def check_catalog(root, errs):
    p = root / "catalog/facts.md"
    if not p.exists():
        return
    seen = set()
    catfacts = {}
    for h, body in sections(read(p)).items():
        rows = tbl(errs, f"catalog/facts.md ({h})", body, HEAD)
        for r in rows:
            fid, text, val, src, acc = r
            if (not re.fullmatch(r"[a-z0-9][a-z0-9-]*", fid) or fid in seen or not text or not val
                    or not src.startswith("https://") or pdate(acc) is None):
                E(errs, "CATALOG", "catalog/facts.md", f"invalid row {fid!r} (needs unique id, text, value, https source, date)")
            if fid.endswith("-signup") and not SIGNUP.fullmatch(val):
                E(errs, "CATALOG", "catalog/facts.md", f"{fid}: invalid sign-up value")
            seen.add(fid)
            catfacts[fid] = (val, True)
    if not seen:
        E(errs, "CATALOG", "catalog/facts.md", "no facts")
    sp = root / "catalog/stacks.md"
    if sp.exists():
        rows = tbl(errs, "catalog/stacks.md", read(sp), ["ID", "Pola", "Komponen", "Fakta", "Daftar", "Catatan"])
        if not rows:
            E(errs, "CATALOG", "catalog/stacks.md", "no patterns")
        pids = set()
        for r in rows:
            sid, pola, komp, fk, daftar, cat = r
            refs = ids_in(fk)
            where = f"catalog/stacks.md {sid}"
            if not re.fullmatch(r"s-[a-z0-9-]+", sid) or sid in pids or not pola or not komp or not cat:
                E(errs, "CATALOG", where, "invalid or duplicate id, or empty pattern fields")
            pids.add(sid)
            unknown = [f for f in refs if f not in catfacts]
            if unknown:
                E(errs, "CATALOG", where, f"cites unknown facts {unknown}")
                continue
            sg = signup_of(refs, catfacts)
            if sg is None:
                E(errs, "CATALOG", where, "must cite at least one -signup fact")
            elif daftar != f"kartu={sg[0]};hp={sg[1]}":
                E(errs, "CATALOG", where, f"Daftar must be kartu={sg[0]};hp={sg[1]} (computed from cited sign-up facts)")
    check_elemen_catalog(root, catfacts, errs)


def load_elemen(root):
    p = root / "catalog/elemen.md"
    return {r[0]: r for r in tbl([], "", read(p), ELEM_HEAD)} if p.exists() else {}


def check_elemen_catalog(root, catfacts, errs):
    p = root / "catalog/elemen.md"
    if not p.exists():
        return
    rows = tbl(errs, "catalog/elemen.md", read(p), ELEM_HEAD)
    seen, plain = set(), set()
    for eid, kat, nama, kirim, fk, cat in rows:
        where = f"catalog/elemen.md {eid}"
        if kat not in ELEM_PREFIX or not re.fullmatch(r"e-" + ELEM_PREFIX.get(kat, "?") + r"-[a-z0-9-]+", eid) or eid in seen:
            E(errs, "ELEMEN", where, "id must be e-<prefix>-<name> matching its category, and unique")
        seen.add(eid)
        if not nama or not cat or kirim not in ELEM_DELIVERY:
            E(errs, "ELEMEN", where, f"name, note, and delivery in {sorted(ELEM_DELIVERY)} required")
        refs = ids_in(fk)
        if kirim == "tanpa":
            plain.add(kat)
            if refs:
                E(errs, "ELEMEN", where, "a no-dependency (tanpa) option cites no facts")
        elif not refs:
            E(errs, "ELEMEN", where, "an option with a library must cite at least one fact")
        for f in refs:
            if f not in catfacts:
                E(errs, "ELEMEN", where, f"cites unknown fact {f}")
    for kat in sorted(set(ELEM_PREFIX) - plain):
        E(errs, "ELEMEN", "catalog/elemen.md", f"category {kat} needs a no-dependency (tanpa) option")
    if not rows:
        E(errs, "ELEMEN", "catalog/elemen.md", "no elements")


def check_repo(root, errs):
    for f in REQUIRED:
        if not (root / f).exists():
            E(errs, "REPO", f, "missing")
    for t in TEMPLATES:
        p = root / "templates" / t
        if not p.exists():
            E(errs, "REPO", f"templates/{t}", "missing")
        elif "{{slug}}" not in read(p):
            E(errs, "REPO", f"templates/{t}", "must contain {{slug}}")
    for t_ in UX_TEMPLATES:
        p_ = root / "sub/ux/templates" / t_
        if not p_.exists():
            E(errs, "REPO", f"sub/ux/templates/{t_}", "missing")
        elif "{{slug}}" not in read(p_):
            E(errs, "REPO", f"sub/ux/templates/{t_}", "must contain {{slug}}")
    for t_ in BE_TEMPLATES:
        p_ = root / "sub/backend/templates" / t_
        if not p_.exists():
            E(errs, "REPO", f"sub/backend/templates/{t_}", "missing")
        elif "{{slug}}" not in read(p_):
            E(errs, "REPO", f"sub/backend/templates/{t_}", "must contain {{slug}}")
    for t_ in FE_TEMPLATES:
        p_ = root / "sub/frontend/templates" / t_
        if not p_.exists():
            E(errs, "REPO", f"sub/frontend/templates/{t_}", "missing")
        elif "{{slug}}" not in read(p_):
            E(errs, "REPO", f"sub/frontend/templates/{t_}", "must contain {{slug}}")
    for t_ in BR_TEMPLATES:
        p_ = root / "sub/brief/templates" / t_
        if not p_.exists():
            E(errs, "REPO", f"sub/brief/templates/{t_}", "missing")
        elif "{{slug}}" not in read(p_):
            E(errs, "REPO", f"sub/brief/templates/{t_}", "must contain {{slug}}")
    if not (root / "apps").is_dir():
        E(errs, "REPO", "apps", "directory missing")
    if (root / "AGENTS.md").exists():
        low = read(root / "AGENTS.md").lower()
        for ph in AGENTS_PHRASES:
            if ph not in low:
                E(errs, "REPO", "AGENTS.md", f"missing rule: {ph}")
    if (root / "WORKFLOW.md").exists():
        t = read(root / "WORKFLOW.md")
        rows = tbl(errs, "WORKFLOW.md", sections(t).get("Stages", ""),
                   ["A", "Stage", "Artifact", "Gate (observable)", "Verifier", "Decision"])
        if [r[0] for r in rows] != STAGES:
            E(errs, "REPO", "WORKFLOW.md", "stage table must list A0..A8 in order")
        for r in rows:
            if not r[3]:
                E(errs, "REPO", "WORKFLOW.md", f"{r[0]} has no gate")
            if not {v.strip() for v in r[4].split("+")} <= VERIFIERS:
                E(errs, "REPO", "WORKFLOW.md", f"{r[0]} verifier not in {sorted(VERIFIERS)}")
        for k in ("K1", "K2", "K3"):
            if f"**{k}**" not in t:
                E(errs, "REPO", "WORKFLOW.md", f"decision {k} missing")
    if (root / "docs/techniques.md").exists() and len(re.findall(r"https://", read(root / "docs/techniques.md"))) < 3:
        E(errs, "REPO", "docs/techniques.md", "needs at least 3 source URLs")
    docs = [root / f for f in ("README.md", "AGENTS.md", "WORKFLOW.md")]
    docs += sorted((root / "docs").glob("*.md")) + sorted((root / "prompts").glob("*.md")) + sorted((root / "sub").glob("*/*.md"))
    for f in docs:
        if not f.exists():
            continue
        for tgt in re.findall(r"\]\(([^)\s]+)\)", read(f)):
            if tgt.startswith(("http", "mailto")):
                continue
            path, _, anchor = tgt.partition("#")
            dest = (f.parent / path) if path else f
            if not dest.exists():
                E(errs, "REPO", rel(f, root), f"broken link {tgt}")
            elif anchor and dest.suffix == ".md":
                heads = [slug_of(h) for h in re.findall(r"^#+ (.+)$", read(dest), re.M)]
                if anchor not in heads:
                    E(errs, "REPO", rel(f, root), f"broken anchor {tgt}")
    check_catalog(root, errs)


def app_dirs(root, errs):
    out = []
    for base in ("apps", "examples"):
        b = root / base
        if not b.is_dir():
            continue
        for p in sorted(b.iterdir()):
            if p.is_dir() and not p.name.startswith("."):
                out.append(p)
            elif p.is_file() and p.name not in (".gitkeep", "README.md"):
                E(errs, "STRAY", f"{base}/{p.name}", "only app folders allowed here")
    return out


def ids_in(cell):
    return [x.strip() for x in re.split(r"[,;]", cell) if x.strip() and x.strip() != "-"]


# ---------------------------------------------------------------- UX sub-workflow

EVAL_IDS = [f"E{i}" for i in range(1, 13)]
EVAL_MECH = {"E1", "E2", "E3", "E4", "E6", "E9", "E10"}
FENCE = re.compile(r"```.*?```", re.S)


def _lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lum(h):
    r_, g_, b_ = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * _lin(r_) + 0.7152 * _lin(g_) + 0.0722 * _lin(b_)


def ratio(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def nofence(s):
    return FENCE.sub("", s)


def load_origins(d):
    celah, lingkup = {}, {}
    if (d / "CELAH.md").exists():
        for r in tbl([], "", clean(read(d / "CELAH.md")), ["ID", "Tahap", "Celah", "Jenis", "Cara", "Dampak", "Sumber", "Diakses", "Keputusan", "Status"]):
            celah[r[0]] = r
    if (d / "brief/LINGKUP.md").exists():
        for r in tbl([], "", sections(read(d / "brief/LINGKUP.md")).get("Lingkup", ""), ["ID", "Butir", "Status", "Alasan"]):
            lingkup[r[0]] = r
    return celah, lingkup


def check_origins(errs, where, rows, expected, d, complete):
    """Every UI item (screen, flow, style, persona) traces to the operator, an in-scope item, or an intent gap."""
    celah, lingkup = load_origins(d)
    got = {}
    for b, s in rows:
        if b not in expected or b in got:
            E(errs, "ASAL", where, f"origin row {b!r}: must be a known item, listed once")
            continue
        got[b] = s
        m = re.fullmatch(r"lingkup:(L\d+)", s)
        g = re.fullmatch(r"celah:(C\d+)", s)
        if s.startswith("operator:"):
            if len(s[9:].split()) < 3:
                E(errs, "ASAL", where, f"{b}: 'operator:' needs the operator's words or a summary of at least 3 words")
        elif m:
            if m[1] not in lingkup or lingkup[m[1]][2] != "masuk":
                E(errs, "ASAL", where, f"{b}: {m[1]} must be an in-scope (masuk) item in brief/LINGKUP.md")
        elif g:
            c = celah.get(g[1])
            if c is None or c[3] != "niat" or c[4] == "riset":
                E(errs, "ASAL", where, f"{b}: {g[1]} must be an intent (niat) gap in CELAH.md settled by asking or a low-impact default")
        else:
            E(errs, "ASAL", where, f"{b}: source must be 'operator: <words>', 'lingkup:L<n>', or 'celah:C<n>'")
    if complete:
        for b in sorted(expected - set(got)):
            E(errs, "ASAL", where, f"{b}: no origin recorded; UI, flows, and style are never invented")


ELEM_REQUIRES = {"e-komp-daisyui": "e-css-tailwind"}  # fact el-daisy-req: daisyUI needs Tailwind
_POLL = {}


def _norm(x):
    return re.sub(r"[^a-z0-9]", "", x.lower())


def elem_matches(pref, pil):
    """An operator preference names the element itself, never just its category word."""
    if pref == pil.lower():
        return True
    w = _norm(pref)
    if len(w) < 3:
        return False
    if pil.startswith("kustom:"):
        n = _norm(pil[7:])
        return bool(n) and (w in n or n in w)
    parts = pil.split("-", 2)
    suffix = _norm(parts[2]) if len(parts) == 3 else ""
    return bool(suffix) and (suffix == w or suffix in w)


def brief_elem_prefs(d):
    out = {}
    if (d / "BRIEF.md").exists():
        for l in clean(sections(frontmatter(read(d / "BRIEF.md"))[1]).get("Ditetapkan", "")).splitlines():
            m = re.fullmatch(r"- elemen-([a-z]+): (\S.*)", l.strip())
            if m and m[1] in ELEM_PREFIX:
                out[m[1]] = m[2].strip().lower()
    return out


def check_elemen_choice(root, d, where, rows, complete, errs):
    cat = load_elemen(root)
    celah, lingkup = load_origins(d)
    prefs = brief_elem_prefs(d)
    got = {}
    for kat, pil, dasar in rows:
        if kat not in ELEM_PREFIX or kat in got:
            E(errs, "ELEMEN", where, f"row {kat!r}: category must be one of {sorted(ELEM_PREFIX)}, listed once")
            continue
        got[kat] = pil
        if pil == "tidak-perlu":
            if len(dasar.split()) < 3 and not re.fullmatch(r"lingkup:L\d+", dasar):
                E(errs, "ELEMEN", where, f"{kat}: 'tidak-perlu' needs a reason of at least 3 words")
            if kat in prefs:
                E(errs, "ELEMEN", where, f"{kat}: operator preference exists in BRIEF, so the category is needed")
            continue
        custom = pil.startswith("kustom:")
        known = None if custom else cat.get(pil)
        if custom:
            if not pil[7:].strip():
                E(errs, "ELEMEN", where, f"{kat}: 'kustom:' needs a name")
        elif known is None or known[1] != kat:
            E(errs, "ELEMEN", where, f"{kat}: Pilihan must be an id of that category in catalog/elemen.md or 'kustom:<nama>'")
            continue
        lib = custom or known[3] != "tanpa"
        m, g = re.fullmatch(r"lingkup:(L\d+)", dasar), re.fullmatch(r"celah:(C\d+)", dasar)
        if dasar == "polos":
            if lib:
                E(errs, "ELEMEN", where, f"{kat}: 'polos' is only for a no-dependency option; a library needs a recorded origin")
        elif dasar.startswith("operator:"):
            if len(dasar[9:].split()) < 3:
                E(errs, "ELEMEN", where, f"{kat}: 'operator:' needs at least 3 words")
        elif custom:
            E(errs, "ELEMEN", where, f"{kat}: a custom element needs 'operator: <words>'")
        elif m:
            if m[1] not in lingkup or lingkup[m[1]][2] != "masuk":
                E(errs, "ELEMEN", where, f"{kat}: {m[1]} must be an in-scope (masuk) item")
        elif g:
            c = celah.get(g[1])
            if c is None or c[3] not in ("praktik", "niat"):
                E(errs, "ELEMEN", where, f"{kat}: {g[1]} must be a practice or intent gap in CELAH.md")
        else:
            E(errs, "ELEMEN", where, f"{kat}: Dasar must be 'polos' (no-dependency option), 'operator: <words>', 'lingkup:L<n>', or 'celah:C<n>'")
        if kat in prefs:
            want = prefs[kat]
            if not elem_matches(want, pil):
                E(errs, "ELEMEN", where, f"{kat}: operator preference {want!r} (BRIEF Ditetapkan) is not what Pilihan {pil!r} names")
            elif not dasar.startswith("operator:"):
                E(errs, "ELEMEN", where, f"{kat}: an operator preference must have Dasar 'operator: <words>'")
    for pil in list(got.values()):
        need = ELEM_REQUIRES.get(pil)
        if need and need not in got.values():
            E(errs, "ELEMEN", where, f"{pil} requires {need} (catalog fact el-daisy-req)")
    if complete:
        for kat in sorted(set(ELEM_PREFIX) - set(got)):
            E(errs, "ELEMEN", where, f"{kat}: no element choice; choose a catalog option or the no-dependency one")
    for kat in sorted(set(prefs) - set(got)):
        if complete:
            E(errs, "ELEMEN", where, f"{kat}: operator preference in BRIEF is missing from Elemen")


def check_ux_sub(root, d, w, eff, done, rilis, errs):
    ux = d / "ux"
    need_all = eff("ux-depth") == "rinci" and ("A4" in done or rilis)
    if eff("ux-depth") == "rinci" and not ux.is_dir() and need_all:
        E(errs, "TAHAP", w, "ux-depth rinci requires the ux/ folder (PENGGUNA, SISTEM, WIREFRAME, EVALUASI)")
        return
    if not ux.is_dir():
        return
    for f in UX_TEMPLATES:
        if need_all and not (ux / f).exists():
            E(errs, "TAHAP", f"{w}/ux", f"{f} missing")
    touch = int(eff("touch-target") or 44)

    # UX.md core (screens, flows)
    screens, flows = {}, {}
    if (d / "UX.md").exists():
        su = sections(read(d / "UX.md"))
        for r in tbl([], "", su.get("Layar", ""), ["ID", "Layar", "Tujuan", "Elemen", "Keadaan"]):
            screens[r[0]] = set(ids_in(r[4]))
        for r in tbl([], "", su.get("Aliran", ""), ["ID", "Aliran", "Langkah", "Layar", "API", "Galat"]):
            flows[r[0]] = r

    # SISTEM
    tokens, colors, comps, bps, mech_fail = {}, {}, {}, [], set()
    sp = ux / "SISTEM.md"
    if sp.exists():
        wsx = f"{w}/ux/SISTEM.md"
        s = sections(read(sp))
        if need_all and len(clean(s.get("Gaya", "")).split()) < 10:
            E(errs, "SISTEM", wsx, "Gaya needs at least 10 words")
        for r in tbl(errs, wsx, s.get("Warna", ""), ["Token", "Hex", "Peran"]):
            if (not re.fullmatch(r"[a-z][a-z0-9-]*", r[0]) or r[0] in colors or not re.fullmatch(r"#[0-9A-Fa-f]{6}", r[1])
                    or r[2] not in ("latar", "teks", "ui", "status")):
                E(errs, "KONTRAS", wsx, f"color token {r[0]!r}: unique lowercase name, #RRGGBB hex, role in latar/teks/ui/status")
                continue
            colors[r[0]] = (r[1], r[2])
        covered = set()
        large_refs = []
        for r in tbl(errs, wsx, s.get("Kontras", ""), ["Teks", "Latar", "Jenis", "Rasio"]):
            fg, bg, kind_raw, st = r
            kind, _, tref = kind_raw.partition(":")
            if kind == "teks-besar":
                large_refs.append((fg, bg, tref))
            if (fg not in colors or bg not in colors or kind not in ("teks", "teks-besar", "ui")
                    or (kind != "teks-besar" and tref)):
                E(errs, "KONTRAS", wsx, f"pair {fg}/{bg}: known color tokens and kind teks/teks-besar/ui required")
                continue
            try:
                stated = float(st)
            except ValueError:
                E(errs, "KONTRAS", wsx, f"pair {fg}/{bg}: Rasio must be a number")
                continue
            got = ratio(colors[fg][0], colors[bg][0])
            need = 4.5 if kind == "teks" else 3.0
            covered.add(fg)
            if got < need:
                E(errs, "KONTRAS", wsx, f"pair {fg}/{bg}: contrast {got:.2f} below {need} for {kind}")
                mech_fail.add("E2" if kind == "ui" else "E1")
            if abs(got - stated) > 0.05:
                E(errs, "KONTRAS", wsx, f"pair {fg}/{bg}: stated ratio {st} differs from computed {got:.2f}")
        for name, (hx, role) in colors.items():
            if role in ("teks", "ui") and name not in covered and (s.get("Kontras") or need_all):
                E(errs, "KONTRAS", wsx, f"color {name} (role {role}) is not in any contrast pair")
        sizes, weights = {}, {}
        for r in tbl(errs, wsx, s.get("Tipografi", ""), ["Token", "Ukuran", "Tinggi baris", "Bobot", "Pakai"]):
            ok = all(x.isdigit() for x in r[1:4]) and r[0] and r[4]
            if not ok or not 1.2 <= int(r[2]) / max(int(r[1]), 1) <= 2.0 or int(r[3]) not in range(100, 1000, 100):
                E(errs, "TIPOGRAFI", wsx, f"type token {r[0]!r}: integer size, line height 1.2-2.0x size, weight 100-900 step 100")
                continue
            sizes[r[0]] = int(r[1])
            weights[r[0]] = int(r[3])
            tokens[r[0]] = "tipografi"
        for fg, bg, tref in large_refs:
            sz, wt = sizes.get(tref, 0), weights.get(tref, 0)
            if not (sz >= 24 or (sz >= 19 and wt >= 700)):
                E(errs, "KONTRAS", wsx, f"pair {fg}/{bg}: 'teks-besar:<token>' needs a type token of >= 24 px, or >= 19 px and bold (WCAG large text)")
                mech_fail.add("E1")
        if (need_all or sizes) and sizes.get("badan", 0) < 16:
            E(errs, "TIPOGRAFI", wsx, "token 'badan' with size >= 16 px required (workflow heuristic for body text)")
        sp_rows = tbl(errs, wsx, s.get("Jarak", ""), ["Token", "Nilai"])
        vals = [int(r[1]) if r[1].isdigit() else -1 for r in sp_rows]
        if sp_rows and (len(vals) < 3 or any(v <= 0 or v % 4 for v in vals) or vals != sorted(set(vals))):
            E(errs, "JARAK", wsx, "spacing: >= 3 tokens, positive multiples of 4, strictly ascending")
        for r in sp_rows:
            tokens[r[0]] = "jarak"
        bp = tbl(errs, wsx, s.get("Titik henti", ""), ["Nama", "Lebar min", "Kolom"])
        widths = [int(r[1]) if r[1].isdigit() else -1 for r in bp]
        if bp and (len(bp) < 2 or any(v < 0 for v in widths) or widths != sorted(set(widths)) or widths[0] > 320
                   or any(not r[2].isdigit() or int(r[2]) < 1 for r in bp)):
            E(errs, "TITIK", wsx, "breakpoints: >= 2, ascending widths, smallest <= 320 (reflow), columns >= 1")
            mech_fail.add("E9")
        bps = [r[0] for r in bp]
        for n in colors:
            tokens[n] = "warna"
        crow = tbl(errs, wsx, s.get("Komponen", ""), ["Komponen", "Interaktif", "Keadaan", "Token", "Target", "Akses"])
        for r in crow:
            name, inter, states, toks, tgt, akses = r
            st = set(ids_in(states))
            bad = [x for x in ids_in(toks) if x not in tokens]
            if (not name or name in comps or inter not in ("ya", "tidak") or not st or not akses or bad):
                E(errs, "KOMP", wsx, f"component {name!r}: unique name, Interaktif ya/tidak, states, access note, and known tokens required {bad or ''}")
                continue
            if inter == "ya":
                if not {"normal", "fokus"} <= st:
                    E(errs, "KOMP", wsx, f"interactive component {name} needs states normal and fokus")
                    mech_fail.add("E4")
                if not tgt.isdigit() or int(tgt) < touch:
                    E(errs, "TARGET", wsx, f"interactive component {name}: target {tgt} px below {touch} px")
                    mech_fail.add("E3")
            comps[name] = inter == "ya"
        mot = False
        for r in tbl(errs, wsx, s.get("Interaksi", ""), ["ID", "Pemicu", "Respons", "Umpan balik", "Gerak"]):
            if not re.fullmatch(r"X\d+", r[0]) or r[4] not in ("tidak", "singkat") or not r[1] or not r[2] or not r[3]:
                E(errs, "INTERAKSI", wsx, f"interaction {r[0]!r}: id X<n>, trigger, response, feedback, Gerak tidak/singkat required")
            mot = mot or r[4] == "singkat"
        if mot and "prefers-reduced-motion" not in s.get("Interaksi", ""):
            E(errs, "INTERAKSI", wsx, "motion requires a 'prefers-reduced-motion' rule in the Interaksi section")
            mech_fail.add("E10")
        if need_all and not (colors and sizes and sp_rows and bp and comps):
            E(errs, "SISTEM", wsx, "Warna, Tipografi, Jarak, Titik henti, and Komponen are required")
        el_rows = tbl(errs, wsx, s.get("Elemen", ""), ["Kategori", "Pilihan", "Dasar"])
        if need_all or el_rows:
            check_elemen_choice(root, d, wsx, el_rows, need_all, errs)

    # WIREFRAME
    used = set()
    wp = ux / "WIREFRAME.md"
    wire = {}
    if wp.exists():
        wwf = f"{w}/ux/WIREFRAME.md"
        for h, body in sections(read(wp)).items():
            m = re.match(r"(S\d+) \S", h)
            if not m:
                E(errs, "WIRE", wwf, f"heading '## {h}' must be '## S<n> <name>'")
                continue
            sid = m.group(1)
            wire[sid] = body
            code = re.search(r"```[a-z]*\n(.*?)```", body, re.S)
            if not code or len([l for l in code.group(1).splitlines() if l.strip()]) < 4:
                E(errs, "WIRE", wwf, f"{sid}: wireframe code block with at least 4 lines required")
            plain = nofence(body)
            km = re.search(r"^Komponen: (.+)$", plain, re.M)
            cl = ids_in(km.group(1)) if km else []
            if not cl:
                E(errs, "WIRE", wwf, f"{sid}: 'Komponen:' line required")
            for c in cl:
                if comps and c not in comps:
                    E(errs, "WIRE", wwf, f"{sid}: unknown component {c}")
                used.add(c)
            fm_ = re.search(r"^Urutan fokus: (.+)$", plain, re.M)
            if not fm_ or len([x for x in fm_.group(1).split(">") if x.strip()]) < 2:
                E(errs, "WIRE", wwf, f"{sid}: 'Urutan fokus: a > b > ...' with at least 2 items required")
                mech_fail.add("E6")
            rs = set(re.findall(r"^- ([^:\n]+):\s*\S", plain.split("Responsif:", 1)[1] if "Responsif:" in plain else "", re.M))
            if bps and not set(bps) <= rs:
                E(errs, "WIRE", wwf, f"{sid}: Responsif must cover every breakpoint {bps}")
            rows = tbl(errs, wwf, plain, ["Keadaan", "Tampilan", "Teks"])
            got = {r[0] for r in rows}
            if sid in screens and got != screens[sid]:
                E(errs, "WIRE", wwf, f"{sid}: Keadaan rows {sorted(got)} must equal the states in UX.md {sorted(screens[sid])}")
            for r in rows:
                if not r[1] or (r[0] in ("galat", "kosong") and (not r[2] or r[2] == "-")):
                    E(errs, "WIRE", wwf, f"{sid}/{r[0]}: description required; galat and kosong also need text")
        for sid in screens:
            if sid not in wire:
                E(errs, "WIRE", wwf, f"screen {sid} from UX.md has no wireframe section")
        for sid in wire:
            if screens and sid not in screens:
                E(errs, "WIRE", wwf, f"wireframe {sid} is not a screen in UX.md")
        for c in comps:
            if wire and c not in used:
                E(errs, "KOMP", wwf, f"component {c} is not used by any wireframe")

    # PENGGUNA
    pg = ux / "PENGGUNA.md"
    if pg.exists():
        wpg = f"{w}/ux/PENGGUNA.md"
        s = sections(read(pg))
        per = tbl(errs, wpg, s.get("Persona", ""), ["ID", "Persona", "Konteks", "Kebutuhan"])
        tug = tbl(errs, wpg, s.get("Tugas", ""), ["ID", "Persona", "Tugas", "Aliran", "Ukuran sukses"])
        pids = {r[0] for r in per}
        check_origins(errs, wpg, tbl(errs, wpg, s.get("Asal", ""), ["Butir", "Sumber"]), pids, d, need_all)
        if len(per) > 3 or any(not re.fullmatch(r"P\d+", r[0]) or not all(r[1:]) for r in per) or len(pids) != len(per):
            E(errs, "PENGGUNA", wpg, "at most 3 personas with id P<n>, name, context, and needs")
        covered = set()
        for r in tug:
            fl = ids_in(r[3])
            if (not re.fullmatch(r"T\d+", r[0]) or r[1] not in pids or not r[2] or not r[4] or not fl
                    or (flows and any(f not in flows for f in fl))):
                E(errs, "PENGGUNA", wpg, f"task {r[0]!r}: id T<n>, existing persona, task, known flows, and success measure required")
            covered |= set(fl)
        if (need_all or tug) and flows:
            for f in flows:
                if f not in covered:
                    E(errs, "PENGGUNA", wpg, f"flow {f} is not covered by any task")
        if need_all and (not per or not tug):
            E(errs, "PENGGUNA", wpg, "Persona and Tugas are required")

    # EVALUASI
    ev = ux / "EVALUASI.md"
    if ev.exists():
        wev = f"{w}/ux/EVALUASI.md"
        rows = tbl(errs, wev, sections(read(ev)).get("Pemeriksaan", ""), ["ID", "Pemeriksaan", "Acuan", "Hasil", "Bukti"])
        if (rows or need_all) and [r[0] for r in rows] != EVAL_IDS:
            E(errs, "EVAL", wev, f"must list {EVAL_IDS[0]}..{EVAL_IDS[-1]} in order")
        for r in rows:
            if r[3] not in ("lulus", "gagal", "belum") or not r[1] or not r[2]:
                E(errs, "EVAL", wev, f"{r[0]}: check, reference, and result lulus/gagal/belum required")
                continue
            if need_all and r[3] != "lulus":
                E(errs, "EVAL", wev, f"{r[0]} must be lulus although A4 is done")
            if r[3] == "lulus" and not r[4]:
                E(errs, "EVAL", wev, f"{r[0]}: evidence required")
            if r[3] == "lulus" and r[0] in EVAL_MECH and r[0] in mech_fail:
                E(errs, "EVAL", wev, f"{r[0]} is marked lulus but the mechanical check fails")


# ---------------------------------------------------------------- Backend sub-workflow

BEVAL_IDS = [f"B{i}" for i in range(1, 13)]
BEVAL_MECH = {f"B{i}" for i in range(1, 12)}
COLTYPES = {"teks", "bulat", "desimal", "boolean", "waktu", "id", "biner"}
OWASP = {
    "API1": "Broken Object Level Authorization", "API2": "Broken Authentication",
    "API3": "Broken Object Property Level Authorization", "API4": "Unrestricted Resource Consumption",
    "API5": "Broken Function Level Authorization", "API6": "Unrestricted Access to Sensitive Business Flows",
    "API7": "Server Side Request Forgery", "API8": "Security Misconfiguration",
    "API9": "Improper Inventory Management", "API10": "Unsafe Consumption of APIs",
}
SNAKE = re.compile(r"[a-z][a-z0-9_]*")
SIZE_UNITS = {"mb": 1.0, "gb": 1000.0, "mib": 1.048576, "gib": 1073.741824}


def _num(s):
    return float(s) if re.fullmatch(r"\d+(?:\.\d+)?", s) else None


def check_backend_sub(root, d, w, eff, done, rilis, errs):
    be = d / "backend"
    depth = eff("backend-depth") == "rinci"
    need_all = depth and ("A3" in done or rilis)
    if need_all and not be.is_dir():
        E(errs, "TAHAP", w, "backend-depth rinci requires the backend/ folder (DATA, API, KEAMANAN, EVALUASI)")
        return
    if not be.is_dir():
        return
    for f in BE_TEMPLATES:
        if need_all and not (be / f).exists():
            E(errs, "TAHAP", f"{w}/backend", f"{f} missing")
    page_max = int(eff("page-max") or 100)
    fail = set()

    # context from BLUEPRINT and STACK
    apis, bdata, bsecrets, structure = {}, {}, set(), ""
    if (d / "BLUEPRINT.md").exists():
        sp = sections(read(d / "BLUEPRINT.md"))
        code = re.search(r"```[a-z]*\n(.*?)```", sp.get("Struktur", ""), re.S)
        structure = code.group(1) if code else ""
        for r in tbl([], "", sp.get("API", ""), ["ID", "Metode", "Jalur", "Auth", "Masukan", "Keluaran", "Galat"]):
            apis[r[0]] = r
        for r in tbl([], "", sp.get("Data", ""), ["Entitas", "Kolom", "Relasi", "Indeks"]):
            bdata[r[0]] = r
        bsecrets = {r[0] for r in tbl([], "", sp.get("Rahasia", ""), ["Nama", "Dipakai oleh", "Disimpan di"])}
    comps, caps = [], []
    if (d / "STACK.md").exists():
        s2 = sections(read(d / "STACK.md"))
        comps = tbl([], "", s2.get("Komponen", ""), ["Lapisan", "Komponen", "Peran", "Paket", "Fakta", "Kendali biaya", "USD/bln"])
        caps = tbl([], "", s2.get("Kapasitas", ""), ["Metrik", "Puncak", "Batas", "Satuan", "Fakta"])
    base_files = {l.strip().split()[0].rsplit("/", 1)[-1] for l in structure.splitlines() if l.strip()}

    # DATA
    ents = {}
    dp = be / "DATA.md"
    if dp.exists():
        wd = f"{w}/backend/DATA.md"
        s = sections(read(dp))
        for r in tbl(errs, wd, s.get("Kolom", ""), ["Entitas", "Kolom", "Tipe", "Wajib"]):
            if (not SNAKE.fullmatch(r[0]) or not SNAKE.fullmatch(r[1]) or r[2] not in COLTYPES
                    or r[3] not in ("ya", "tidak") or r[1] in ents.get(r[0], {})):
                E(errs, "DATA", wd, f"column {r[0]}.{r[1]}: snake_case names, unique, type in {sorted(COLTYPES)}, Wajib ya/tidak")
                fail.add("B8")
                continue
            ents.setdefault(r[0], {})[r[1]] = (r[2], r[3])
        keyed, pks, idxs = set(), {}, {}
        krows = tbl(errs, wd, s.get("Kunci", ""), ["Entitas", "Kunci utama", "Indeks", "Relasi"])
        for r in krows:
            ent, pk, idx, rl = r
            if ent not in ents or ent in keyed or pk not in ents.get(ent, {}) or ents[ent][pk][1] != "ya":
                E(errs, "DATA", wd, f"key row {ent!r}: known entity once, primary key must be a required column of it")
                fail.add("B8")
                continue
            keyed.add(ent)
            pks[ent] = pk
            idxs[ent] = ids_in(idx)
            for c in idxs[ent]:
                if c not in ents[ent]:
                    E(errs, "DATA", wd, f"index {ent}.{c} is not a column")
                    fail.add("B8")
        for r in krows:
            for rel_ in ids_in(r[3]):
                m = re.fullmatch(r"([a-z0-9_]+)->([a-z0-9_]+)\.([a-z0-9_]+)", rel_)
                if not m or m[1] not in ents.get(r[0], {}) or m[2] not in pks or pks[m[2]] != m[3]:
                    E(errs, "DATA", wd, f"relation {rel_!r} of {r[0]}: use col->entity.pk with an existing primary key")
                    fail.add("B8")
        if (ents or need_all) and set(ents) - keyed:
            E(errs, "DATA", wd, f"entities without a key row: {sorted(set(ents) - keyed)}")
            fail.add("B8")
        if bdata and (ents or need_all):
            if set(ents) != set(bdata):
                E(errs, "DATA", wd, "entities must equal BLUEPRINT Data")
                fail.add("B8")
            for e_, r in bdata.items():
                if e_ in ents and set(ents[e_]) != set(ids_in(r[1])):
                    E(errs, "DATA", wd, f"columns of {e_} must equal BLUEPRINT Data")
                    fail.add("B8")
                if e_ in idxs and set(idxs[e_]) != set(ids_in(r[3])):
                    E(errs, "DATA", wd, f"indexes of {e_} must equal BLUEPRINT Data")
                    fail.add("B8")
        size = tbl(errs, wd, s.get("Ukuran", ""), ["Entitas", "Baris puncak", "Byte per baris", "Perkiraan MB", "Retensi"])
        total = 0.0
        names = [r[0] for r in size]
        if (size or need_all) and (set(names) != set(ents) or len(names) != len(set(names))):
            E(errs, "DATA", wd, "Ukuran must list every entity exactly once")
            fail.add("B9")
        for r in size:
            if not (r[1].isdigit() and r[2].isdigit() and int(r[1]) > 0 and int(r[2]) > 0) or _num(r[3]) is None or not r[4]:
                E(errs, "DATA", wd, f"size row {r[0]!r}: positive integer rows and bytes, numeric MB, retention required")
                fail.add("B9")
                continue
            calc = int(r[1]) * int(r[2]) / 1e6
            if abs(calc - float(r[3])) > max(0.05, 0.02 * calc):
                E(errs, "DATA", wd, f"size {r[0]}: stated {r[3]} MB differs from computed {calc:.2f} MB")
                fail.add("B9")
            total += calc
        mb = [(c, SIZE_UNITS[c[3].strip().lower()]) for c in caps if c[3].strip().lower() in SIZE_UNITS]
        if size and not mb:
            E(errs, "DATA", wd, f"STACK Kapasitas needs a row with a size unit {sorted(SIZE_UNITS)} to check the data size against")
            fail.add("B9")
        for c, k in mb:
            if _num(c[1]) is not None and total > float(c[1]) * k + 0.05:
                E(errs, "DATA", wd, f"estimated {total:.2f} MB exceeds the capacity peak {c[1]} {c[3]} in STACK Kapasitas; redo A2")
                fail.add("B9")
        mig = tbl(errs, wd, s.get("Migrasi", ""), ["Berkas", "Isi", "Balik"])
        if need_all and not mig:
            E(errs, "DATA", wd, "at least one migration row required")
            fail.add("B11")
        for r in mig:
            if not r[0] or not r[1] or not r[2] or r[0].rsplit("/", 1)[-1] not in base_files:
                E(errs, "DATA", wd, f"migration {r[0]!r}: file must appear in BLUEPRINT Struktur, with content and a way back")
                fail.add("B11")
        if (need_all or clean(s.get("Cadangan", ""))) and len(clean(s.get("Cadangan", "")).split()) < 8:
            E(errs, "DATA", wd, "Cadangan needs at least 8 words describing backup and restore")
            fail.add("B11")

    # API
    contracts = {}
    ap = be / "API.md"
    if ap.exists():
        wa = f"{w}/backend/API.md"
        s = sections(read(ap))
        for r in tbl(errs, wa, s.get("Kontrak", ""), ["ID", "Idempoten", "Batas laju", "Halaman", "Sukses", "Galat"]):
            i, idem, rate, page, ok, ec = r
            if i not in apis or i in contracts:
                E(errs, "KONTRAK", wa, f"contract {i!r}: must be a unique endpoint id from BLUEPRINT API")
                fail.add("B1")
                continue
            contracts[i] = r
            _, m, path, auth, inp, _, bgal = apis[i]
            if idem not in ("ya", "tidak", "kunci") or (m in ("GET", "PUT", "DELETE") and idem != "ya") or (m == "POST" and idem == "ya"):
                E(errs, "KONTRAK", wa, f"{i}: Idempoten ya/tidak/kunci; GET, PUT, DELETE must be ya and POST must not be ya (RFC 9110 9.2.2)")
                fail.add("B7")
            if not re.fullmatch(r"[1-9]\d*/(detik|menit|jam)", rate):
                E(errs, "KONTRAK", wa, f"{i}: Batas laju must look like 60/menit")
                fail.add("B5")
            coll = m == "GET" and ":" not in path
            pm = re.fullmatch(r"maks (\d+)", page)
            if coll and (not pm or not 1 <= int(pm[1]) <= page_max):
                E(errs, "KONTRAK", wa, f"{i}: collection GET needs Halaman 'maks <n>' with n <= page-max ({page_max})")
                fail.add("B5")
            if not coll and page != "-":
                E(errs, "KONTRAK", wa, f"{i}: Halaman must be '-' for a non-collection endpoint")
                fail.add("B5")
            okmap = {"GET": {200}, "POST": {200, 201, 202, 204}, "PUT": {200, 204}, "PATCH": {200, 204}, "DELETE": {200, 204}}
            if not ok.isdigit() or int(ok) not in okmap[m]:
                E(errs, "KONTRAK", wa, f"{i}: Sukses {ok!r} not valid for {m} (allowed {sorted(okmap[m])})")
                fail.add("B6")
            codes = ids_in(ec)
            if (not codes or any(not c.isdigit() or not 400 <= int(c) <= 599 for c in codes) or len(set(codes)) != len(codes)
                    or codes != sorted(codes)):
                E(errs, "KONTRAK", wa, f"{i}: Galat must be unique ascending codes 400-599")
                fail.add("B6")
                continue
            if set(codes) != set(ids_in(bgal)):
                E(errs, "KONTRAK", wa, f"{i}: Galat must equal the BLUEPRINT error list")
                fail.add("B1")
            req = {"429", "500"}
            if auth != "publik":
                req.add("401")
            if ":" in path:
                req.add("404")
            if inp.strip().lower() not in ("-", "tidak ada"):
                req.add("400")
            if not req <= set(codes):
                E(errs, "KONTRAK", wa, f"{i}: Galat missing {sorted(req - set(codes))}")
                fail.add("B6")
        if (contracts or need_all) and set(contracts) != set(apis):
            E(errs, "KONTRAK", wa, f"Kontrak must cover every BLUEPRINT endpoint; missing {sorted(set(apis) - set(contracts))}")
            fail.add("B1")
        seen = set()
        for r in tbl(errs, wa, s.get("Masukan", ""), ["API", "Kolom", "Tipe", "Wajib", "Aturan"]):
            a, k, t, req_, rule = r
            if (a not in apis or (a, k) in seen or not SNAKE.fullmatch(k) or t not in COLTYPES | {"enum"}
                    or req_ not in ("ya", "tidak") or not rule):
                E(errs, "KONTRAK", wa, f"input {a}.{k}: known API, unique snake_case field, type, Wajib ya/tidak, rule required")
                fail.add("B4")
                continue
            seen.add((a, k))
            if (t == "teks" and not re.search(r"\bmaks \d+", rule)) or (t == "bulat" and not re.search(r"\d+\.\.\d+", rule)):
                E(errs, "KONTRAK", wa, f"input {a}.{k}: teks needs 'maks <n>' and bulat needs '<min>..<maks>'")
                fail.add("B4")
        have = {a for a, _ in seen}
        for i, r in apis.items():
            if (need_all or seen) and r[4].strip().lower() not in ("-", "tidak ada") and i not in have:
                E(errs, "KONTRAK", wa, f"{i}: BLUEPRINT lists input but Masukan has no rows")
                fail.add("B4")

    # KEAMANAN
    roles = {}
    kp = be / "KEAMANAN.md"
    if kp.exists():
        wk = f"{w}/backend/KEAMANAN.md"
        s = sections(read(kp))
        for r in tbl(errs, wk, s.get("Peran", ""), ["Peran", "Cara masuk", "Kredensial"]):
            if not SNAKE.fullmatch(r[0]) or r[0] in roles or not r[1] or (r[2] != "-" and r[2] not in bsecrets):
                E(errs, "AMAN", wk, f"role {r[0]!r}: unique snake_case name, entry method, credential must be a BLUEPRINT secret or '-'")
                fail.add("B2")
                continue
            roles[r[0]] = r
        priv = {i for i, r in apis.items() if r[3] != "publik"}
        if (need_all or roles or s.get("Akses")) and priv and not roles:
            E(errs, "AMAN", wk, "non-public endpoints require at least one role")
            fail.add("B2")
        acc = {}
        for r in tbl(errs, wk, s.get("Akses", ""), ["API", "Peran", "Pemeriksaan objek"]):
            i, rl, ob = r
            rr = ids_in(rl)
            if i not in apis or i in acc or apis[i][3] == "publik" or not rr or any(x not in roles for x in rr):
                E(errs, "AMAN", wk, f"access {i!r}: unique non-public endpoint with defined roles")
                fail.add("B2")
                continue
            acc[i] = r
            if ":" in apis[i][2] and len(ob.split()) < 4:
                E(errs, "AMAN", wk, f"{i}: parameterized endpoint needs an object check of at least 4 words")
                fail.add("B3")
            if ":" not in apis[i][2] and ob != "-":
                E(errs, "AMAN", wk, f"{i}: Pemeriksaan objek must be '-' without a path parameter")
                fail.add("B3")
        if (need_all or acc) and priv - set(acc):
            E(errs, "AMAN", wk, f"non-public endpoints missing from Akses: {sorted(priv - set(acc))}")
            fail.add("B2")
        if len(roles) > 1:
            for i in priv:
                if i in contracts and "403" not in ids_in(contracts[i][5]):
                    E(errs, "KONTRAK", f"{w}/backend/API.md", f"{i}: more than one role requires 403")
                    fail.add("B6")
        thr = tbl(errs, wk, s.get("Ancaman", ""), ["ID", "Risiko", "Status", "Kendali"])
        if (thr or need_all) and [r[0] for r in thr] != list(OWASP):
            E(errs, "AMAN", wk, "Ancaman must list API1..API10 in order")
        musts = set()
        if any(":" in apis[i][2] for i in priv):
            musts.add("API1")
        if priv:
            musts.add("API2")
        if len(roles) > 1:
            musts.add("API5")
        musts |= {"API4", "API9"}
        for r in thr:
            if not need_all and not r[2] and not r[3]:
                continue
            if r[0] not in OWASP or r[1] != OWASP[r[0]] or r[2] not in ("berlaku", "tidak-berlaku") or len(r[3].split()) < 6:
                E(errs, "AMAN", wk, f"{r[0]}: exact OWASP 2023 title, Status berlaku/tidak-berlaku, control of at least 6 words")
                continue
            if r[2] == "tidak-berlaku" and r[0] in musts:
                E(errs, "AMAN", wk, f"{r[0]} cannot be tidak-berlaku for this app")
                fail.add({"API1": "B3", "API2": "B2", "API5": "B2", "API4": "B5"}.get(r[0], "B10"))
        pol = {r[0]: r[1] for r in tbl(errs, wk, s.get("Kebijakan", ""), ["Kebijakan", "Nilai"])}
        if not need_all and not any(pol.values()):
            pol = {}
        if (need_all or pol) and set(pol) != {"cors", "transport", "batas-laju"}:
            E(errs, "AMAN", wk, "Kebijakan must have exactly cors, transport, batas-laju")
            fail.add("B10")
        elif pol:
            if pol["transport"] != "https":
                E(errs, "AMAN", wk, "transport must be https")
                fail.add("B10")
            cors = pol["cors"]
            if cors != "same-origin" and not all(re.fullmatch(r"https://[A-Za-z0-9.-]+(:\d+)?", o) for o in ids_in(cors)):
                E(errs, "AMAN", wk, "cors must be same-origin or a list of https origins (no wildcard)")
                fail.add("B10")
            if pol["batas-laju"] != "kode-aplikasi" and pol["batas-laju"].lower() not in {c[1].lower() for c in comps}:
                E(errs, "AMAN", wk, "batas-laju must be kode-aplikasi or a component in STACK Komponen (else back to A2)")
                fail.add("B10")
        sec = tbl(errs, wk, s.get("Rahasia", ""), ["Nama", "Rotasi"])
        if (need_all or sec) and ({r[0] for r in sec} != bsecrets or any(not r[1] for r in sec)):
            E(errs, "AMAN", wk, "Rahasia names must equal BLUEPRINT Rahasia, each with a rotation plan")
            fail.add("B10")
        log = tbl(errs, wk, s.get("Pencatatan", ""), ["Peristiwa", "Isi log", "Dilarang di log"])
        if (need_all or log) and (len(log) < 2 or any(not all(r) for r in log)):
            E(errs, "AMAN", wk, "Pencatatan needs at least 2 complete rows")

    # EVALUASI
    ev = be / "EVALUASI.md"
    if ev.exists():
        wev = f"{w}/backend/EVALUASI.md"
        rows = tbl(errs, wev, sections(read(ev)).get("Pemeriksaan", ""), ["ID", "Pemeriksaan", "Acuan", "Hasil", "Bukti"])
        if (rows or need_all) and [r[0] for r in rows] != BEVAL_IDS:
            E(errs, "BEVAL", wev, f"must list {BEVAL_IDS[0]}..{BEVAL_IDS[-1]} in order")
        for r in rows:
            if r[3] not in ("lulus", "gagal", "belum") or not r[1] or not r[2]:
                E(errs, "BEVAL", wev, f"{r[0]}: check, reference, and result lulus/gagal/belum required")
                continue
            if need_all and r[3] != "lulus":
                E(errs, "BEVAL", wev, f"{r[0]} must be lulus although A3 is done")
            if r[3] == "lulus" and not r[4]:
                E(errs, "BEVAL", wev, f"{r[0]}: evidence required")
            if r[3] == "lulus" and r[0] in BEVAL_MECH and r[0] in fail:
                E(errs, "BEVAL", wev, f"{r[0]} is marked lulus but the mechanical check fails")


# ---------------------------------------------------------------- Frontend sub-workflow

FEVAL_IDS = [f"F{i}" for i in range(1, 11)]
FEVAL_MECH = {f"F{i}" for i in range(1, 10)}
CWV = {"lcp": 2500.0, "inp": 200.0, "cls": 0.1}
TEMPAT = {"server", "memori", "url", "penyimpanan-lokal", "cookie"}


def check_frontend_sub(root, d, w, eff, done, rilis, errs):
    fe = d / "frontend"
    depth = eff("frontend-depth") == "rinci"
    need_all = depth and ("A5" in done or rilis)
    if need_all and not fe.is_dir():
        E(errs, "TAHAP", w, "frontend-depth rinci requires the frontend/ folder (ARSITEKTUR, EVALUASI)")
        return
    if not fe.is_dir():
        return
    for f in FE_TEMPLATES:
        if need_all and not (fe / f).exists():
            E(errs, "TAHAP", f"{w}/frontend", f"{f} missing")
    fail = set()
    headroom = float(eff("headroom") or 1)

    # context
    apis, structure, screens, flows, dcomps = {}, "", {}, {}, {}
    if (d / "BLUEPRINT.md").exists():
        sp = sections(read(d / "BLUEPRINT.md"))
        code = re.search(r"```[a-z]*\n(.*?)```", sp.get("Struktur", ""), re.S)
        structure = code.group(1) if code else ""
        for r in tbl([], "", sp.get("API", ""), ["ID", "Metode", "Jalur", "Auth", "Masukan", "Keluaran", "Galat"]):
            apis[r[0]] = r
    if (d / "UX.md").exists():
        su = sections(read(d / "UX.md"))
        for r in tbl([], "", su.get("Layar", ""), ["ID", "Layar", "Tujuan", "Elemen", "Keadaan"]):
            screens[r[0]] = set(ids_in(r[4]))
        for r in tbl([], "", su.get("Aliran", ""), ["ID", "Aliran", "Langkah", "Layar", "API", "Galat"]):
            flows[r[0]] = (set(ids_in(r[3])), set(ids_in(r[4])))
    if (d / "ux/SISTEM.md").exists():
        for r in tbl([], "", sections(read(d / "ux/SISTEM.md")).get("Komponen", ""), ["Komponen", "Interaktif", "Keadaan", "Token", "Target", "Akses"]):
            dcomps[r[0]] = r[1] == "ya"
    caps = []
    if (d / "STACK.md").exists():
        caps = tbl([], "", sections(read(d / "STACK.md")).get("Kapasitas", ""), ["Metrik", "Puncak", "Batas", "Satuan", "Fakta"])
    users = None
    if (d / "BRIEF.md").exists():
        m = re.search(r"^- pengguna: (\d+)", read(d / "BRIEF.md"), re.M)
        users = int(m[1]) if m else None
    base_files = {l.strip().split()[0].rsplit("/", 1)[-1] for l in structure.splitlines() if l.strip()}

    ap = fe / "ARSITEKTUR.md"
    if ap.exists():
        wa = f"{w}/frontend/ARSITEKTUR.md"
        s = sections(read(ap))

        # Data first (route access depends on it)
        data = tbl(errs, wa, s.get("Data", ""), ["Layar", "API", "Pemicu", "Cache"])
        per_screen_api = {}
        poll = 0.0
        for r in data:
            sc, a, trig, cache = r
            if sc not in screens or a not in apis:
                E(errs, "FRONT", wa, f"data row {sc}/{a}: known screen and BLUEPRINT API required")
                fail.add("F3")
                continue
            per_screen_api.setdefault(sc, set()).add(a)
            get = apis[a][1] == "GET"
            tm = re.fullmatch(r"interval:(\d+)detik", trig)
            if trig not in ("muat", "aksi") and not (tm and int(tm[1]) >= 10 and get):
                E(errs, "FRONT", wa, f"data row {sc}/{a}: Pemicu muat, aksi, or interval:<n>detik (n >= 10, GET only)")
                fail.add("F4")
            elif tm:
                if users is None:
                    E(errs, "FRONT", wa, "polling needs a 'pengguna: <n>' line in BRIEF Beban to compute its load")
                    fail.add("F4")
                else:
                    poll += users * 28800 / int(tm[1])
            cm = re.fullmatch(r"waktu:(\d+)detik", cache)
            if cache not in ("tidak", "sesi") and not (cm and int(cm[1]) >= 1):
                E(errs, "FRONT", wa, f"data row {sc}/{a}: Cache tidak, sesi, or waktu:<n>detik")
                fail.add("F4")
            elif cache != "tidak" and not get:
                E(errs, "FRONT", wa, f"data row {sc}/{a}: only GET APIs may be cached")
                fail.add("F4")
        _POLL[str(d)] = poll
        if poll:
            row = next((c for c in caps if c[3].strip().lower() == "permintaan/hari"), None)
            if row is None or _num(row[1]) is None or _num(row[2]) is None:
                E(errs, "FRONT", wa, "polling needs a Kapasitas row with unit permintaan/hari")
                fail.add("F4")
            elif float(row[1]) + poll > float(row[2]):
                E(errs, "FRONT", wa, f"polling adds {poll:.0f} requests/day; ({row[1]} + polling) exceeds limit {row[2]}")
                fail.add("F4")
        if screens and flows and (data or need_all):
            for fid, (fs, fa) in flows.items():
                for a in fa:
                    if not any(a in per_screen_api.get(sc, set()) for sc in fs):
                        E(errs, "FRONT", wa, f"flow {fid}: API {a} has no call site on a screen of this flow")
                        fail.add("F3")

        # Rute
        routes = tbl(errs, wa, s.get("Rute", ""), ["Rute", "Layar", "Akses"])
        rs = [r[1] for r in routes]
        if (routes or need_all) and screens and (sorted(rs) != sorted(screens)):
            E(errs, "FRONT", wa, "Rute must list every UX screen exactly once")
            fail.add("F1")
        if len({r[0] for r in routes}) != len(routes):
            E(errs, "FRONT", wa, "duplicate route")
            fail.add("F1")
        for r in routes:
            need_auth = any(apis[a][3] != "publik" for a in per_screen_api.get(r[1], set()))
            if not re.fullmatch(r"/[a-z0-9/_-]*", r[0]) or r[2] not in ("publik", "sesi") or (need_auth and r[2] != "sesi"):
                E(errs, "FRONT", wa, f"route {r[0]!r}: path starting with /, Akses publik/sesi, and sesi when its data uses a non-public API")
                fail.add("F1")

        # Komponen
        comp = tbl(errs, wa, s.get("Komponen", ""), ["Berkas", "Komponen", "Layar", "Keadaan", "Pakai"])
        covered, used = {}, set()
        for r in comp:
            f_, name, sc, st, pk = r
            scs, sts, pks = ids_in(sc), set(ids_in(st)), ids_in(pk)
            if (f_.rsplit("/", 1)[-1] not in base_files or not name or not scs or any(x not in screens for x in scs)
                    or not sts or not pks):
                E(errs, "FRONT", wa, f"component {name!r}: file in BLUEPRINT Struktur, known screens, states, and used design components required")
                fail.add("F2")
                continue
            for x in scs:
                if not sts <= screens[x]:
                    E(errs, "FRONT", wa, f"component {name}: states {sorted(sts - screens[x])} are not states of {x}")
                    fail.add("F2")
                covered.setdefault(x, set()).update(sts)
            for x in pks:
                if dcomps and x not in dcomps:
                    E(errs, "FRONT", wa, f"component {name}: design component {x!r} is not in ux/SISTEM Komponen")
                    fail.add("F8")
            used |= set(pks)
        if screens and (comp or need_all):
            for sc, sts in screens.items():
                if covered.get(sc, set()) != sts:
                    E(errs, "FRONT", wa, f"screen {sc}: component states {sorted(covered.get(sc, set()))} must equal UX states {sorted(sts)}")
                    fail.add("F2")
        if comp or need_all:
            for n, inter in dcomps.items():
                if inter and n not in used:
                    E(errs, "FRONT", wa, f"interactive design component {n!r} is not used by any component")
                    fail.add("F8")

        # Status
        stt = tbl(errs, wa, s.get("Status", ""), ["Data", "Tempat", "Alasan"])
        for r in stt:
            if not r[0] or r[1] not in TEMPAT or not r[2]:
                E(errs, "FRONT", wa, f"state row {r[0]!r}: Tempat in {sorted(TEMPAT)} and a reason required")
                fail.add("F7")
            elif re.search(r"token|kredensial|sandi", r[0], re.I) and r[1] == "penyimpanan-lokal" and len(r[2].split()) < 8:
                E(errs, "FRONT", wa, f"state {r[0]!r}: credential in penyimpanan-lokal needs a reason of at least 8 words")
                fail.add("F7")
        if (need_all or stt) and any(r[3] != "publik" for r in apis.values()) and not any(re.search(r"token|kredensial|sandi", r[0], re.I) for r in stt):
            E(errs, "FRONT", wa, "an app with non-public APIs needs a credential row in Status")
            fail.add("F7")
        if need_all and not stt:
            E(errs, "FRONT", wa, "Status needs at least one row")
            fail.add("F7")

        # Galat
        gal = tbl(errs, wa, s.get("Galat", ""), ["Kode", "Perilaku UI", "Layar"])
        gcodes = set()
        for r in gal:
            if r[0] in gcodes or not r[0].isdigit() or len(r[1].split()) < 4 or r[2] not in screens or "galat" not in screens[r[2]]:
                E(errs, "FRONT", wa, f"error row {r[0]!r}: unique code, behavior of at least 4 words, screen with a galat state")
                fail.add("F9")
            gcodes.add(r[0])
        if apis and (gal or need_all):
            allc = {c for r in apis.values() for c in ids_in(r[6])}
            if gcodes != allc:
                E(errs, "FRONT", wa, f"Galat must cover exactly the API error codes {sorted(allc)}")
                fail.add("F9")

        # Aset and Anggaran
        aset = tbl(errs, wa, s.get("Aset", ""), ["Berkas", "kB"])
        total = 0.0
        for r in aset:
            if r[0].rsplit("/", 1)[-1] not in base_files or _num(r[1]) is None or float(r[1]) <= 0:
                E(errs, "FRONT", wa, f"asset {r[0]!r}: file in BLUEPRINT Struktur and positive numeric kB required")
                fail.add("F5")
            else:
                total += float(r[1])
        if need_all and not aset:
            E(errs, "FRONT", wa, "Aset needs at least one row")
            fail.add("F5")
        bud = {r[0]: r for r in tbl(errs, wa, s.get("Anggaran", ""), ["Metrik", "Nilai", "Satuan", "Sumber"])}
        if (bud or need_all) and set(bud) != {"aset-total", "lcp", "inp", "cls"}:
            E(errs, "FRONT", wa, "Anggaran must have exactly aset-total, lcp, inp, cls")
            fail.add("F6")
        for k, r in bud.items():
            if not need_all and not r[1]:
                continue
            v = _num(r[1])
            if v is None or v <= 0:
                E(errs, "FRONT", wa, f"budget {k}: positive number required")
                fail.add("F5" if k == "aset-total" else "F6")
            elif k in CWV and (v > CWV[k] or r[3] != "cwv"):
                E(errs, "FRONT", wa, f"budget {k}: {r[1]} exceeds the 'good' threshold {CWV[k]:g} or source is not cwv")
                fail.add("F6")
            elif k == "aset-total":
                if r[3] != "operator":
                    E(errs, "FRONT", wa, "aset-total source must be operator")
                    fail.add("F5")
                if total > v:
                    E(errs, "FRONT", wa, f"assets sum to {total:g} kB, above the budget {r[1]} kB")
                    fail.add("F5")
        sup = tbl(errs, wa, s.get("Dukungan", ""), ["Lingkungan", "Cara uji"])
        if (need_all or sup) and (not sup or any(not all(r) for r in sup)):
            E(errs, "FRONT", wa, "Dukungan needs at least one complete row")

    # EVALUASI
    ev = fe / "EVALUASI.md"
    if ev.exists():
        wev = f"{w}/frontend/EVALUASI.md"
        rows = tbl(errs, wev, sections(read(ev)).get("Pemeriksaan", ""), ["ID", "Pemeriksaan", "Acuan", "Hasil", "Bukti"])
        if (rows or need_all) and [r[0] for r in rows] != FEVAL_IDS:
            E(errs, "FEVAL", wev, f"must list {FEVAL_IDS[0]}..{FEVAL_IDS[-1]} in order")
        for r in rows:
            if r[3] not in ("lulus", "gagal", "belum") or not r[1] or not r[2]:
                E(errs, "FEVAL", wev, f"{r[0]}: check, reference, and result lulus/gagal/belum required")
                continue
            if need_all and r[3] != "lulus":
                E(errs, "FEVAL", wev, f"{r[0]} must be lulus although A5 is done")
            if r[3] == "lulus" and not r[4]:
                E(errs, "FEVAL", wev, f"{r[0]}: evidence required")
            if r[3] == "lulus" and r[0] in FEVAL_MECH and r[0] in fail:
                E(errs, "FEVAL", wev, f"{r[0]} is marked lulus but the mechanical check fails")


# ---------------------------------------------------------------- Brief sub-workflow

BREVAL_IDS = [f"R{i}" for i in range(1, 11)]
BREVAL_MECH = {f"R{i}" for i in range(1, 8)}
BR_PARAMS = ["pengguna", "faktor-puncak", "tahun", "byte-per-baris"]
BR_TOTALS = {"permintaan": "permintaan/hari", "baca": "baris/hari", "tulis": "baris/hari", "baru": "baris/hari", "data": "MB"}
BR_KENDALA = {"biaya", "waktu", "hukum", "platform", "tim", "data"}


def _cap_kind(unit):
    u = unit.strip().lower()
    if u == "permintaan/hari":
        return "permintaan"
    if u == "baris/hari":
        return "baris"
    return "data" if u in SIZE_UNITS else None


def check_brief_sub(root, d, w, eff, done, rilis, errs):
    br = d / "brief"
    depth = eff("brief-depth") == "rinci"
    need_all = depth and ("A0" in done or rilis)
    if need_all and not br.is_dir():
        E(errs, "TAHAP", w, "brief-depth rinci requires the brief/ folder (LINGKUP, BEBAN, EVALUASI)")
        return
    if not br.is_dir():
        return
    for f in BR_TEMPLATES:
        if need_all and not (br / f).exists():
            E(errs, "TAHAP", f"{w}/brief", f"{f} missing")
    fail = set()

    # context: BRIEF, STACK, backend DATA
    users, open_assumptions = None, 0
    if (d / "BRIEF.md").exists():
        _, bbody = frontmatter(read(d / "BRIEF.md"))
        sb = sections(bbody)
        m = re.search(r"^- pengguna: (\d+)", sb.get("Beban", ""), re.M)
        users = int(m[1]) if m else None
        open_assumptions = len(re.findall(r"asumsi:", sb.get("Terbuka", "")))
    caps = []
    if (d / "STACK.md").exists():
        caps = tbl([], "", sections(read(d / "STACK.md")).get("Kapasitas", ""), ["Metrik", "Puncak", "Batas", "Satuan", "Fakta"])
    dsize = []
    if (d / "backend/DATA.md").exists():
        dsize = tbl([], "", sections(read(d / "backend/DATA.md")).get("Ukuran", ""), ["Entitas", "Baris puncak", "Byte per baris", "Perkiraan MB", "Retensi"])

    # LINGKUP
    asum, total_users = set(), None
    lp = br / "LINGKUP.md"
    if lp.exists():
        wl = f"{w}/brief/LINGKUP.md"
        s = sections(read(lp))
        pe = tbl(errs, wl, s.get("Pengguna", ""), ["ID", "Pengguna", "Jumlah", "Peran"])
        ids = set()
        for r in pe:
            if not re.fullmatch(r"P\d+", r[0]) or r[0] in ids or not r[1] or not r[3] or not r[2].isdigit() or int(r[2]) < 1:
                E(errs, "LINGKUP", wl, f"user {r[0]!r}: unique id P<n>, name, role, and a positive count required")
                fail.add("R1")
            ids.add(r[0])
        if need_all and not pe:
            E(errs, "LINGKUP", wl, "Pengguna needs at least one row")
            fail.add("R1")
        if pe and all(r[2].isdigit() for r in pe):
            total_users = sum(int(r[2]) for r in pe)
            if users is not None and users != total_users:
                E(errs, "LINGKUP", wl, f"users {total_users} differ from 'pengguna: {users}' in BRIEF Beban")
                fail.add("R1")
        sc = tbl(errs, wl, s.get("Lingkup", ""), ["ID", "Butir", "Status", "Alasan"])
        ids = set()
        for r in sc:
            if (not re.fullmatch(r"L\d+", r[0]) or r[0] in ids or not r[1] or r[2] not in ("masuk", "keluar", "nanti")
                    or (r[2] != "masuk" and len(r[3].split()) < 3)):
                E(errs, "LINGKUP", wl, f"scope {r[0]!r}: unique id L<n>, item, status masuk/keluar/nanti, and a reason of at least 3 words for keluar and nanti")
                fail.add("R2")
            ids.add(r[0])
        if (need_all or sc) and not ({"masuk", "keluar"} <= {r[2] for r in sc}):
            E(errs, "LINGKUP", wl, "Lingkup needs at least one masuk and one keluar item")
            fail.add("R2")
        kb = tbl(errs, wl, s.get("Keberhasilan", ""), ["ID", "Kriteria", "Nilai", "Satuan", "Cara ukur"])
        ids = set()
        for r in kb:
            if (not re.fullmatch(r"T\d+", r[0]) or r[0] in ids or not r[1] or _num(r[2]) is None or not r[3]
                    or len(r[4].split()) < 3):
                E(errs, "LINGKUP", wl, f"criterion {r[0]!r}: unique id T<n>, text, numeric value, unit, and how to measure (at least 3 words)")
                fail.add("R3")
            ids.add(r[0])
        if (need_all or kb) and len(kb) < 2:
            E(errs, "LINGKUP", wl, "Keberhasilan needs at least 2 criteria")
            fail.add("R3")
        kd = tbl(errs, wl, s.get("Kendala", ""), ["Jenis", "Isi"])
        for r in kd:
            if not need_all and not r[1]:
                continue
            if r[0] not in BR_KENDALA or not r[1]:
                E(errs, "LINGKUP", wl, f"constraint {r[0]!r}: Jenis in {sorted(BR_KENDALA)} and content required")
                fail.add("R4")
        cost = [r for r in kd if r[0] == "biaya" and r[1]]
        if (need_all or cost) and not any(eff("cost-mode") in re.findall(r"[a-z]+", r[1].lower()) for r in cost):
            E(errs, "LINGKUP", wl, f"a 'biaya' constraint naming the cost mode {eff('cost-mode')!r} is required")
            fail.add("R4")
        am = tbl(errs, wl, s.get("Asumsi", ""), ["ID", "Asumsi", "Dampak", "Verifikasi", "Status"])
        for r in am:
            if (not re.fullmatch(r"As\d+", r[0]) or r[0] in asum or not r[1] or r[2] not in ("rendah", "sedang", "tinggi")
                    or r[3] not in ("operator", "riset", "uji") or r[4] not in ("terbuka", "terkonfirmasi")):
                E(errs, "LINGKUP", wl, f"assumption {r[0]!r}: unique id As<n>, text, Dampak rendah/sedang/tinggi, Verifikasi operator/riset/uji, Status terbuka/terkonfirmasi")
                fail.add("R4")
            elif need_all and r[2] == "tinggi" and r[4] == "terbuka":
                E(errs, "LINGKUP", wl, f"{r[0]}: a high-impact assumption must be confirmed before A0 is done")
                fail.add("R4")
            asum.add(r[0])
        if need_all and len(am) < open_assumptions:
            E(errs, "LINGKUP", wl, f"BRIEF Terbuka has {open_assumptions} assumption(s) but Asumsi lists only {len(am)}")
            fail.add("R4")

    # BEBAN
    bp = br / "BEBAN.md"
    if bp.exists():
        wb = f"{w}/brief/BEBAN.md"
        s = sections(read(bp))
        par = {}
        prow = tbl(errs, wb, s.get("Parameter", ""), ["Parameter", "Nilai", "Satuan", "Sumber"])
        for r in prow:
            if not need_all and not r[1]:
                continue
            v = _num(r[1])
            if (r[0] not in BR_PARAMS or r[0] in par or v is None or v <= 0 or (r[0] == "faktor-puncak" and v < 1)
                    or not r[2] or not (r[3] == "operator" or (r[3] in asum))):
                E(errs, "BEBAN", wb, f"parameter {r[0]!r}: known unique name, positive number (faktor-puncak >= 1), unit, Sumber operator or an existing assumption id")
                fail.add("R5")
                continue
            par[r[0]] = v
        if (need_all or par) and set(par) != set(BR_PARAMS):
            E(errs, "BEBAN", wb, f"Parameter must define {BR_PARAMS}")
            fail.add("R5")
        if total_users is not None and "pengguna" in par and par["pengguna"] != total_users:
            E(errs, "BEBAN", wb, "parameter pengguna must equal the user total in LINGKUP")
            fail.add("R1")
        if users is not None and "pengguna" in par and par["pengguna"] != users:
            E(errs, "BEBAN", wb, "parameter pengguna must equal 'pengguna' in BRIEF Beban")
            fail.add("R1")
        acts = []
        ids = set()
        for r in tbl(errs, wb, s.get("Tindakan", ""), ["ID", "Tindakan", "Per pengguna per hari", "Permintaan", "Baris dibaca", "Baris ditulis", "Baris baru"]):
            if (not re.fullmatch(r"H\d+", r[0]) or r[0] in ids or not r[1] or not all(x.isdigit() for x in r[2:])
                    or int(r[6]) > int(r[5])):
                E(errs, "BEBAN", wb, f"action {r[0]!r}: unique id H<n>, name, non-negative integers, and Baris baru <= Baris ditulis")
                fail.add("R5")
                continue
            ids.add(r[0])
            acts.append([int(x) for x in r[2:]])
        if need_all and not acts:
            E(errs, "BEBAN", wb, "Tindakan needs at least one row")
            fail.add("R5")
        comp = None
        if acts and set(par) == set(BR_PARAMS):
            n, f_, yrs, byt = par["pengguna"], par["faktor-puncak"], par["tahun"], par["byte-per-baris"]
            new_day = n * sum(a[0] * a[4] for a in acts)
            comp = {"permintaan": math.ceil(n * sum(a[0] * a[1] for a in acts) * f_), "baca": math.ceil(n * sum(a[0] * a[2] for a in acts) * f_),
                    "tulis": math.ceil(n * sum(a[0] * a[3] for a in acts) * f_), "baru": new_day,
                    "data": new_day * byt * 365 * yrs / 1e6}
        tot = tbl(errs, wb, s.get("Total", ""), ["Metrik", "Nilai", "Satuan"])
        stated = {}
        for r in tot:
            if not need_all and not r[1]:
                continue
            if r[0] not in BR_TOTALS or r[0] in stated or _num(r[1]) is None or r[2] != BR_TOTALS[r[0]]:
                E(errs, "BEBAN", wb, f"total {r[0]!r}: known unique metric, numeric value, and unit {BR_TOTALS.get(r[0])!r}")
                fail.add("R5")
                continue
            stated[r[0]] = float(r[1])
        if (need_all or stated) and set(stated) != set(BR_TOTALS):
            E(errs, "BEBAN", wb, f"Total must list {sorted(BR_TOTALS)}")
            fail.add("R5")
        if comp:
            for k, v in stated.items():
                if abs(v - comp[k]) > (0.05 if k == "data" else 1):
                    E(errs, "BEBAN", wb, f"total {k}: stated {v:g} differs from computed {comp[k]:.2f}")
                    fail.add("R5")
        tur = tbl(errs, wb, s.get("Turunan", ""), ["Metrik", "Total"])
        named = set()
        for r in tur:
            row = next((c for c in caps if c[0] == r[0]), None)
            if r[1] not in BR_TOTALS or r[0] in named:
                E(errs, "BEBAN", wb, f"derived {r[0]!r}: unique Metrik and Total in {sorted(BR_TOTALS)}")
                fail.add("R6")
                continue
            named.add(r[0])
            if caps and row is None:
                E(errs, "BEBAN", wb, f"derived metric {r[0]!r} is not a STACK Kapasitas Metrik")
                fail.add("R6")
            elif row is not None:
                kind = _cap_kind(row[3])
                want = {"permintaan": "permintaan", "baca": "baris", "tulis": "baris", "baru": "baris", "data": "data"}[r[1]]
                if kind != want:
                    E(errs, "BEBAN", wb, f"derived {r[0]!r}: Kapasitas unit {row[3]!r} does not fit Total {r[1]}")
                    fail.add("R6")
                elif comp and _num(row[1]) is not None:
                    k = SIZE_UNITS[row[3].strip().lower()] if kind == "data" else 1.0
                    if float(row[1]) * k + 0.05 < comp[r[1]]:
                        E(errs, "BEBAN", wb, f"Kapasitas {r[0]!r}: Puncak {row[1]} {row[3]} is below the computed load {comp[r[1]]:.2f}; redo A2")
                        fail.add("R6")
        if caps and (tur or need_all):
            for c in caps:
                if _cap_kind(c[3]) and c[0] not in named:
                    E(errs, "BEBAN", wb, f"Kapasitas row {c[0]!r} (unit {c[3]}) has no Turunan row")
                    fail.add("R6")
        if comp and dsize and comp["baru"]:
            rows_cap = sum(int(r[1]) for r in dsize if r[1].isdigit())
            need_rows = comp["baru"] * 365 * par["tahun"]
            if rows_cap < need_rows:
                E(errs, "BEBAN", wb, f"backend DATA covers {rows_cap} rows but the brief load grows {need_rows:.0f} rows in {par['tahun']:g} years")
                fail.add("R7")
            if max((int(r[2]) for r in dsize if r[2].isdigit()), default=0) < par["byte-per-baris"]:
                E(errs, "BEBAN", wb, "backend DATA Byte per baris is below the brief parameter byte-per-baris")
                fail.add("R7")

    # EVALUASI
    ev = br / "EVALUASI.md"
    if ev.exists():
        wev = f"{w}/brief/EVALUASI.md"
        rows = tbl(errs, wev, sections(read(ev)).get("Pemeriksaan", ""), ["ID", "Pemeriksaan", "Acuan", "Hasil", "Bukti"])
        if (rows or need_all) and [r[0] for r in rows] != BREVAL_IDS:
            E(errs, "REVAL", wev, f"must list {BREVAL_IDS[0]}..{BREVAL_IDS[-1]} in order")
        for r in rows:
            if r[3] not in ("lulus", "gagal", "belum") or not r[1] or not r[2]:
                E(errs, "REVAL", wev, f"{r[0]}: check, reference, and result lulus/gagal/belum required")
                continue
            if need_all and r[3] != "lulus":
                E(errs, "REVAL", wev, f"{r[0]} must be lulus although A0 is done")
            if r[3] == "lulus" and not r[4]:
                E(errs, "REVAL", wev, f"{r[0]}: evidence required")
            if r[3] == "lulus" and r[0] in BREVAL_MECH and r[0] in fail:
                E(errs, "REVAL", wev, f"{r[0]} is marked lulus but the mechanical check fails")


# ---------------------------------------------------------------- Gap protocol (CELAH.md)

GAP_JENIS = ("fakta", "praktik", "niat")
GAP_CARA = ("riset", "tanya", "bawaan")


def check_celah(root, d, w, done, rilis, errs, asof, maxage):
    cp = d / "CELAH.md"
    if ("A0" in done or rilis) and not cp.exists():
        E(errs, "TAHAP", w, "A0 done but CELAH.md missing (gap protocol)")
    if not cp.exists():
        return
    wc = f"{w}/CELAH.md"
    text = clean(read(cp))
    ref = asof
    if ref is None and (d / "STACK.md").exists():
        ref = pdate(frontmatter(read(d / "STACK.md"))[0].get("diperiksa", ""))
    ref = ref or datetime.date.today()
    rows = tbl(errs, wc, text, ["ID", "Tahap", "Celah", "Jenis", "Cara", "Dampak", "Sumber", "Diakses", "Keputusan", "Status"])
    if not rows and ("A0" in done or rilis) and "tidak ada celah" not in text.lower():
        E(errs, "CELAH", wc, "no gaps listed: add rows, or state 'Tidak ada celah'")
    ids = set()
    for r in rows:
        i, st, gap, jn, cr, dp, src, acc, dec, status = r
        bad = (not re.fullmatch(r"C\d+", i) or i in ids or st not in STAGES or len(gap.split()) < 3 or jn not in GAP_JENIS
               or cr not in GAP_CARA or dp not in ("rendah", "sedang", "tinggi") or status not in ("terbuka", "terkonfirmasi"))
        ids.add(i)
        if bad:
            E(errs, "CELAH", wc, f"gap {i!r}: unique id C<n>, stage A0..A8, gap of at least 3 words, Jenis fakta/praktik/niat, Cara riset/tanya/bawaan, Dampak, Status")
            continue
        if jn == "niat" and cr == "riset":
            E(errs, "CELAH", wc, f"{i}: research cannot settle the operator's intent; ask (tanya) or use a low-impact default (bawaan)")
        if cr == "bawaan" and dp == "tinggi":
            E(errs, "CELAH", wc, f"{i}: a high-impact gap cannot be settled by a default; stop and ask")
        if cr == "riset":
            urls = [u for u in re.split(r"[\s;,]+", src) if u]
            hosts = set()
            for u in urls:
                m = re.fullmatch(r"https://([A-Za-z0-9.-]+)(?:/\S*)?", u)
                if not m:
                    hosts = None
                    break
                hosts.add(m[1].lower())
            if not hosts or len(hosts) < (2 if dp == "tinggi" else 1):
                E(errs, "CELAH", wc, f"{i}: research needs https sources ({'2 distinct hosts' if dp == 'tinggi' else 'at least 1'})")
            dt = pdate(acc)
            if dt is None or dt > ref or (ref - dt).days > maxage:
                E(errs, "CELAH", wc, f"{i}: access date must be a valid date not after {ref} and within {maxage} days")
        else:
            if src not in ("operator", "-") or acc != "-":
                E(errs, "CELAH", wc, f"{i}: Sumber must be 'operator' or '-' and Diakses '-' unless Cara is riset")
        if (status == "terkonfirmasi" or cr == "bawaan") and len(dec.split()) < 3:
            E(errs, "CELAH", wc, f"{i}: Keputusan of at least 3 words required")
        if (st in done or rilis) and status == "terbuka" and dp in ("sedang", "tinggi"):
            E(errs, "CELAH", wc, f"{i}: stage {st} is done but a {dp}-impact gap is still open; confirm it with the operator")


def run_contrast(argv):
    try:
        a, b = argv[2], argv[3]
        assert re.fullmatch(r"#[0-9A-Fa-f]{6}", a) and re.fullmatch(r"#[0-9A-Fa-f]{6}", b)
    except (IndexError, AssertionError):
        print("usage: check.py contrast #RRGGBB #RRGGBB")
        return 2
    import math
    print(f"{math.floor(ratio(a, b) * 100) / 100:.2f}")
    return 0


def check_kebutuhan(errs, where, rows, comps, d, complete):
    seen = {}
    ya = []
    lingkup = load_origins(d)[1]
    for lay, perlu, dasar in rows:
        if lay not in LAYERS or lay in seen or perlu not in ("ya", "tidak") or not dasar:
            E(errs, "KEBUTUHAN", where, f"row {lay!r}: layer in {sorted(LAYERS)} listed once, Perlu ya/tidak, Dasar required")
            continue
        seen[lay] = perlu
        if perlu == "ya":
            ya.append((lay, dasar))
        else:
            lm = re.fullmatch(r"lingkup:(L\d+)", dasar)
            if lm:
                if lm[1] not in lingkup or lingkup[lm[1]][2] == "masuk":
                    E(errs, "KEBUTUHAN", where, f"{lay}: {lm[1]} must be an out-of-scope (keluar or nanti) item")
            elif len(dasar.split()) < 3:
                E(errs, "KEBUTUHAN", where, f"{lay}: a layer that is not needed needs a reason of at least 3 words or 'lingkup:L<n>' for an out-of-scope item")
    need = {l for l, p in seen.items() if p == "ya"}
    check_origins(errs, where, ya, need, d, False)
    if complete:
        for lay in sorted(LAYERS - set(seen)):
            E(errs, "KEBUTUHAN", where, f"{lay}: missing from Kebutuhan; every layer is answered ya or tidak")
    have = {c[0] for c in comps if c[0] in LAYERS}
    if complete or rows:
        for lay in sorted(have - need):
            E(errs, "KEBUTUHAN", where, f"{lay}: has a component but Kebutuhan does not say ya")
        for lay in sorted(need - have):
            E(errs, "KEBUTUHAN", where, f"{lay}: needed (ya) but no component; add one or answer tidak")


def _numfmt(x):
    return str(int(x)) if float(x) == int(x) else f"{x:g}"


def check_readme(errs, d, w, cap, headroom, required):
    p = d / "README.md"
    wr = f"{w}/README.md"
    if not p.exists():
        if required:
            E(errs, "README", wr, "README.md missing: a built app states its limits and performance estimate at the top")
        return
    body = read(p)
    s = sections(body)
    rows = tbl(errs, wr, s.get("Batasan dan estimasi", ""), ["Metrik", "Estimasi puncak", "Batas", "Terpakai", "Status", "Bila terlewati"])
    if not required and not rows:
        return
    h2 = [l[3:].strip() for l in body.splitlines() if l.startswith("## ")]
    if not h2 or h2[0] != "Batasan dan estimasi":
        E(errs, "README", wr, "the first '##' section must be 'Batasan dan estimasi' (limits come first)")
    prose = " ".join(l for l in clean(s.get("Batasan dan estimasi", "")).splitlines() if l.strip() and not l.startswith("|"))
    if len(prose.split()) < 10:
        E(errs, "README", wr, "Batasan dan estimasi needs an introduction of at least 10 words before the table")
    poll = _POLL.get(str(d), 0.0)
    want = {c[0]: c for c in cap}
    first_req = next((c[0] for c in cap if c[3].strip().lower() == "permintaan/hari"), None)
    got, ketat = set(), []
    for metrik, est, bt, pakai, status, akibat in rows:
        c = want.get(metrik)
        if c is None or metrik in got:
            E(errs, "README", wr, f"row {metrik!r}: must be a Kapasitas metric of STACK.md, listed once")
            continue
        got.add(metrik)
        try:
            pk = float(c[1]) + (math.ceil(poll) if metrik == first_req else 0)
            lim = float(c[2])
        except ValueError:
            continue
        if est != _numfmt(pk) or bt != c[2]:
            E(errs, "README", wr, f"{metrik}: Estimasi puncak must be {_numfmt(pk)} (STACK Puncak plus polling) and Batas {c[2]}")
        if pk > 0 and lim > 0:
            if pakai != f"{pk / lim * 100:.1f}%":
                E(errs, "README", wr, f"{metrik}: Terpakai must be {pk / lim * 100:.1f}% (computed)")
            exp = "aman" if lim / pk >= headroom else "ketat"
            if status != exp:
                E(errs, "README", wr, f"{metrik}: Status must be {exp} (limit/peak against headroom {headroom})")
            if exp == "ketat":
                ketat.append(metrik)
        if len(akibat.split()) < 3:
            E(errs, "README", wr, f"{metrik}: 'Bila terlewati' needs at least 3 words (what happens, or that the source does not say)")
    for m_ in sorted(set(want) - got):
        E(errs, "README", wr, f"Kapasitas metric {m_!r} is missing from the table")
    perf = clean(s.get("Estimasi kinerja", ""))
    if len(perf.split()) < 15:
        E(errs, "README", wr, "section 'Estimasi kinerja' needs at least 15 words")
    for m_ in ketat:
        if m_.lower() not in perf.lower():
            E(errs, "README", wr, f"Estimasi kinerja must discuss the tight metric {m_!r}")


def check_app(root, d, defaults, errs, asof=None):
    _POLL.pop(str(d), None)
    slug = d.name
    w = rel(d, root)
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        E(errs, "ID", w, "folder name must be a lowercase slug")
    bp = d / "BRIEF.md"
    if not bp.exists():
        E(errs, "FILE", w, "BRIEF.md missing")
        return
    fm, body = frontmatter(read(bp))
    wb = f"{w}/BRIEF.md"
    if fm.get("slug") != slug:
        E(errs, "ID", wb, "front matter slug must equal folder name")
    status = fm.get("status", "")
    if status not in ("draf", "rilis"):
        E(errs, "SET", wb, "status must be draf or rilis")
    for k, v in fm.items():
        if k in defaults:
            if not valid_setting(v, defaults[k][1]):
                E(errs, "SET", wb, f"invalid value for {k}: {v}")
        elif k not in ("slug", "status"):
            E(errs, "SET", wb, f"unknown key {k}")
    rilis = status == "rilis"

    def eff(k):
        return fm.get(k) or defaults.get(k, ("", ""))[0]

    mode = eff("cost-mode")
    budget = float(eff("budget-usd") or 0)
    headroom = float(eff("headroom") or 1)
    maxage = int(eff("fact-max-age-days") or 30)

    # STATE
    st = d / "STATE.md"
    done = set()
    kid = {}
    if not st.exists():
        E(errs, "FILE", w, "STATE.md missing")
    else:
        ws = f"{w}/STATE.md"
        ss = sections(read(st))
        tah = tbl(errs, ws, ss.get("Tahap", ""), ["Tahap", "Status", "Bukti"])
        if [r[0] for r in tah] != STAGES:
            E(errs, "TAHAP", ws, "must list A0..A8 in order")
        broke = False
        for r in tah:
            if r[1] not in ("todo", "doing", "done"):
                E(errs, "TAHAP", ws, f"{r[0]}: status must be todo, doing, or done")
            elif r[1] == "done":
                if broke:
                    E(errs, "TAHAP", ws, f"{r[0]} is done but an earlier stage is not")
                if not r[2]:
                    E(errs, "TAHAP", ws, f"{r[0]} done without evidence")
                done.add(r[0])
            else:
                broke = True
        kep = tbl(errs, ws, ss.get("Keputusan", ""), ["K", "Keputusan", "Oleh", "Tanggal"])
        for r in kep:
            if r[0] not in ("K1", "K2", "K3") or r[2] not in ("operator", "auto") or not pdate(r[3]) or not r[1]:
                E(errs, "KEP", ws, f"invalid decision row {r[0]!r}")
            kid.setdefault(r[0], []).append(r)
        for k, after in (("K1", "A2"), ("K2", "A4")):
            if after in done and k not in kid:
                E(errs, "KEP", ws, f"{k} missing although {after} is done")
        if "A7" in done or rilis:
            if "K3" not in kid or not (kid["K3"][0][2] == "operator" and "rilis disetujui" in kid["K3"][0][1].lower()):
                E(errs, "KEP", ws, "K3 must say 'rilis disetujui' and be by operator")
        if rilis and done != set(STAGES):
            E(errs, "TAHAP", ws, "status rilis requires A0..A8 all done")
        for k in ("K1", "K2"):
            if k in kid and kid[k][0][2] == "auto" and eff("mode") != "auto":
                E(errs, "KEP", ws, f"{k} decided by auto while mode is checkpoint")

    def need(stage, fname):
        if (stage in done or rilis) and not (d / fname).exists():
            E(errs, "TAHAP", w, f"{stage} done but {fname} missing")
        return (d / fname).exists()

    # BRIEF
    sb = sections(body)
    for h in ("Tujuan", "Beban", "Ditetapkan", "Terbuka", "Target deploy", "Batas"):
        if h not in sb:
            E(errs, "FILE", wb, f"section '## {h}' missing")
        elif ("A0" in done or rilis) and h != "Ditetapkan" and not clean(sb[h]):
            E(errs, "FILE", wb, f"section '## {h}' empty although A0 is done")
    fixed = []
    for l in clean(sb.get("Ditetapkan", "")).splitlines():
        if not l.strip():
            continue
        m = re.fullmatch(r"- ([a-z-]+): (\S.*)", l.strip())
        if m and m.group(1).startswith("elemen-") and m.group(1)[7:] in ELEM_PREFIX:
            if len(m.group(2).strip()) < 3:
                E(errs, "DITETAPKAN", wb, f"element preference needs a name of at least 3 characters: {l.strip()}")
            continue
        if not m or m.group(1) not in LAYERS:
            E(errs, "DITETAPKAN", wb, f"line must be '- <layer>: <name>' with layer in {sorted(LAYERS)}: {l.strip()}")
        else:
            fixed.append((m.group(1), m.group(2).lower()))

    # STACK
    sk = d / "STACK.md"
    facts, comps, mon, cap, need_layers = {}, [], 0.0, [], None
    if need("A1", "STACK.md") and sk.exists():
        wk = f"{w}/STACK.md"
        fm2, body2 = frontmatter(read(sk))
        diperiksa = pdate(fm2.get("diperiksa", ""))
        if diperiksa is None and ("A1" in done or rilis or table(sections(body2).get("Fakta", ""))[1]):
            E(errs, "FAKTA", wk, "front matter 'diperiksa' (YYYY-MM-DD) required")
        eff_asof = asof if asof is not None else diperiksa
        s2 = sections(body2)
        facts = fact_rows(errs, wk, s2.get("Fakta", ""), eff_asof, maxage) if eff_asof else {}
        if ("A1" in done or rilis) and not facts:
            E(errs, "FAKTA", wk, "A1 done but no facts")
        comps = tbl(errs, wk, s2.get("Komponen", ""), ["Lapisan", "Komponen", "Peran", "Paket", "Fakta", "Kendali biaya", "USD/bln"])
        cap = tbl(errs, wk, s2.get("Kapasitas", ""), ["Metrik", "Puncak", "Batas", "Satuan", "Fakta"])
        risk = tbl(errs, wk, s2.get("Risiko", ""), ["Risiko", "Kendali"])
        if "A2" in done or rilis:
            if not comps or not cap or not risk or not clean(s2.get("Alasan", "")):
                E(errs, "TAHAP", wk, "A2 done requires Komponen, Kapasitas, Risiko, and Alasan")
        if ("A2" in done or rilis) and comps and not any(c[0] in ("frontend", "runtime") for c in comps):
            E(errs, "LAPISAN", wk, "Komponen needs at least one frontend or runtime component")
        keb = tbl(errs, wk, s2.get("Kebutuhan", ""), ["Lapisan", "Perlu", "Dasar"])
        if "A2" in done or rilis or keb:
            check_kebutuhan(errs, f"{wk} Kebutuhan", keb, comps, d, "A2" in done or rilis)
            if keb:
                need_layers = {x[0] for x in keb if x[1] == "ya"}
        for r in comps:
            lay, name, peran, plan, fk, ctl, usd = r
            where = f"{wk} {name}"
            try:
                u = float(usd)
                if u < 0:
                    raise ValueError
            except ValueError:
                E(errs, "BIAYA", where, "USD/bln must be a non-negative number")
                u = 0.0
            mon += u
            if lay not in LAYERS or plan not in PLANS or ctl not in CONTROLS or not name or not peran:
                E(errs, "KOMPONEN", where, "invalid layer, plan, cost control, name, or role")
                continue
            refs = ids_in(fk)
            for fid in refs:
                if fid not in facts:
                    E(errs, "KOMPONEN", where, f"cites unknown fact {fid}")
                elif not facts[fid][1] and mode != "full":
                    E(errs, "FAKTA", where, f"cites unverified fact {fid}")
            if plan in ("gratis", "berbayar") and not refs:
                E(errs, "KOMPONEN", where, "a hosted component must cite at least one fact")
            if plan == "gratis" and (eff("no-card") == "yes" or eff("no-phone") == "yes"):
                sg = signup_of(refs, facts)
                if sg is None:
                    E(errs, "SYARAT", where, "free component must cite a -signup fact (sign-up requirements)")
                else:
                    if eff("no-card") == "yes" and sg[0] != "tidak":
                        E(errs, "SYARAT", where, f"no-card is yes but sign-up card requirement is {sg[0]}")
                    if eff("no-phone") == "yes" and sg[1] != "tidak":
                        E(errs, "SYARAT", where, f"no-phone is yes but sign-up phone requirement is {sg[1]}")
            if plan == "mandiri" and lay in ("runtime", "data", "cache", "storage", "queue") and not refs:
                E(errs, "KOMPONEN", where, "self-run infrastructure must cite a fact showing where it runs and its limits")
            if plan in ("gratis", "mandiri") and u != 0:
                E(errs, "BIAYA", where, f"plan {plan} must have USD/bln = 0")
            if plan == "berbayar" and u <= 0:
                E(errs, "BIAYA", where, "paid plan needs a USD/bln estimate above 0")
            if mode == "zero":
                if u != 0:
                    E(errs, "BIAYA", where, "cost-mode zero requires USD/bln = 0")
                if plan == "berbayar":
                    E(errs, "BIAYA", where, "cost-mode zero forbids a paid plan")
                if plan == "gratis" and ctl not in STRONG:
                    E(errs, "BIAYA", where, f"free component needs cost control in {sorted(STRONG)}")
            elif mode in ("low", "custom") and plan == "gratis" and ctl == "tidak-ada":
                E(errs, "BIAYA", where, "free component without any cost control")
        if mode in ("zero", "low", "custom") and mon > (0 if mode == "zero" else budget):
            E(errs, "BIAYA", wk, f"monthly estimate {mon} exceeds budget {0 if mode == 'zero' else budget}")
        for lay, name in fixed:
            if "A2" in done or rilis or comps:
                if not any(c[0] == lay and re.search(r"(?<![a-z0-9])" + re.escape(name) + r"(?![a-z0-9])", c[1].lower()) for c in comps):
                    E(errs, "DITETAPKAN", wk, f"operator-fixed {lay}: {name} missing from Komponen")
        for r in cap:
            metrik, pk, bt, unit, fk = r
            where = f"{wk} {metrik}"
            try:
                pkv, btv = float(pk), float(bt)
            except ValueError:
                E(errs, "KAPASITAS", where, "Puncak and Batas must be plain numbers")
                continue
            refs = ids_in(fk)
            if not refs or not unit or any(f not in facts for f in refs):
                E(errs, "KAPASITAS", where, "unit and existing fact ids required")
                continue
            if not any(bt in nums(facts[f][0]) for f in refs):
                E(errs, "KAPASITAS", where, f"Batas {bt} does not equal a number in the cited fact value")
            if any(not facts[f][1] for f in refs) and mode != "full":
                E(errs, "FAKTA", where, "capacity limit rests on an unverified fact")
            if mode != "full" and (pkv <= 0 or pkv > btv):
                E(errs, "KAPASITAS", where, f"peak {pk} exceeds the limit {bt}: the app cannot serve its own brief (a tight margin is allowed and is disclosed in README.md)")
    elif "A1" in done or "A2" in done:
        pass

    # BLUEPRINT
    bpf = d / "BLUEPRINT.md"
    apis = {}
    if need("A3", "BLUEPRINT.md") and bpf.exists():
        wp = f"{w}/BLUEPRINT.md"
        sp = sections(read(bpf))
        code = re.search(r"```[a-z]*\n(.*?)```", sp.get("Struktur", ""), re.S)
        lines = [l for l in (code.group(1).splitlines() if code else []) if l.strip() and not l.strip().startswith("<!--")]
        if ("A3" in done or rilis) and len(lines) < 5:
            E(errs, "STRUKTUR", wp, "structure must list several files (at least 5 lines), not a single file")
        data = tbl(errs, wp, sp.get("Data", ""), ["Entitas", "Kolom", "Relasi", "Indeks"])
        api = tbl(errs, wp, sp.get("API", ""), ["ID", "Metode", "Jalur", "Auth", "Masukan", "Keluaran", "Galat"])
        sec = tbl(errs, wp, sp.get("Rahasia", ""), ["Nama", "Dipakai oleh", "Disimpan di"])
        # Data rows are required unless STACK Kebutuhan says no data layer; API rows unless it says no runtime layer
        if ("A3" in done or rilis) and ((not data and (need_layers is None or "data" in need_layers))
                                        or (not api and (need_layers is None or "runtime" in need_layers))):
            E(errs, "TAHAP", wp, "A3 done requires Data rows (unless Kebutuhan says data tidak) and API rows (unless it says runtime tidak)")
        for r in api:
            if (not re.fullmatch(r"A\d+", r[0]) or r[0] in apis or r[1] not in METHODS or not r[2].startswith("/")
                    or r[3] not in AUTHS or not r[4] or not r[5] or not r[6]):
                E(errs, "API", wp, f"invalid endpoint {r[0]!r}")
            apis[r[0]] = r
        for r in sec:
            if not re.fullmatch(r"[A-Z][A-Z0-9_]{2,}", r[0]) or not r[1] or not r[2]:
                E(errs, "RAHASIA", wp, f"secret {r[0]!r}: UPPER_SNAKE name, user, and store required (names only)")

    # UX
    ux = d / "UX.md"
    flows = {}
    if need("A4", "UX.md") and ux.exists():
        wu = f"{w}/UX.md"
        su = sections(read(ux))
        scr = tbl(errs, wu, su.get("Layar", ""), ["ID", "Layar", "Tujuan", "Elemen", "Keadaan"])
        flw = tbl(errs, wu, su.get("Aliran", ""), ["ID", "Aliran", "Langkah", "Layar", "API", "Galat"])
        nav = tbl(errs, wu, su.get("Navigasi", ""), ["Dari", "Ke", "Pemicu"])
        if ("A4" in done or rilis) and (not scr or not flw or not clean(su.get("Gaya", "")) or not clean(su.get("Aksesibilitas", ""))):
            E(errs, "TAHAP", wu, "A4 done requires Layar, Aliran, Gaya, and Aksesibilitas")
        sids = [r[0] for r in scr]
        if len(set(sids)) != len(sids):
            E(errs, "UX", wu, "duplicate screen id")
        for r in scr:
            states = set(ids_in(r[4]))
            if not re.fullmatch(r"S\d+", r[0]) or not r[1] or not r[2] or not r[3] or not {"normal", "galat"} <= states:
                E(errs, "UX", wu, f"screen {r[0]!r}: id S<n>, purpose, elements, and states including normal and galat required")
        check_origins(errs, wu, tbl(errs, wu, su.get("Asal", ""), ["Butir", "Sumber"]), set(sids) | {r[0] for r in flw} | {"Gaya"}, d,
                      "A4" in done or rilis)
        used = set()
        for r in flw:
            fid, name, steps, sc, ap, err = r
            flows[fid] = r
            n = len([s for s in re.split(r"->|→", steps) if s.strip()])
            sref = ids_in(sc)
            if not re.fullmatch(r"U\d+", fid) or not name or n < 3 or not err:
                E(errs, "UX", wu, f"flow {fid!r}: id U<n>, name, >=3 steps joined by ->, and an error path required")
            for s in sref:
                if s not in sids:
                    E(errs, "UX", wu, f"flow {fid} references unknown screen {s}")
            if not sref:
                E(errs, "UX", wu, f"flow {fid} has no screen")
            used |= set(sref)
            for a in ids_in(ap):
                if a not in apis:
                    E(errs, "API", wu, f"flow {fid} references unknown API {a}")
        for s in sids:
            if flw and s not in used:
                E(errs, "UX", wu, f"screen {s} is not used by any flow")
        reached = set()
        for r in nav:
            if r[0] not in sids or r[1] not in sids or not r[2]:
                E(errs, "UX", wu, f"navigation row {r[0]}->{r[1]} invalid")
            reached.add(r[1])
        for s in sids[1:]:
            if scr and s not in reached:
                E(errs, "UX", wu, f"screen {s} is not reachable by navigation")
        if apis and flw:
            called = {a for r in flw for a in ids_in(r[4])}
            for a in apis:
                if a not in called:
                    E(errs, "API", wu, f"endpoint {a} is not used by any flow")

    check_celah(root, d, w, done, rilis, errs, asof, maxage)
    check_brief_sub(root, d, w, eff, done, rilis, errs)
    check_ux_sub(root, d, w, eff, done, rilis, errs)
    check_backend_sub(root, d, w, eff, done, rilis, errs)
    check_frontend_sub(root, d, w, eff, done, rilis, errs)

    # DEPLOY
    dp = d / "DEPLOY.md"
    if need("A5", "DEPLOY.md") and dp.exists():
        wd = f"{w}/DEPLOY.md"
        sd = sections(read(dp))
        env = tbl(errs, wd, sd.get("Lingkungan", ""), ["Lingkungan", "Platform", "Perintah", "Sumber", "Diakses"])
        names = [c[1].lower() for c in comps]
        for r in env:
            lg, plat, cmd, src, acc = r
            ok_plat = plat.lower() in names if names else True
            if lg not in ENVS or not plat or not cmd or not ok_plat:
                E(errs, "DEPLOY", wd, f"row {lg}/{plat}: environment in {sorted(ENVS)}, command, and a platform from Komponen required")
            if src.startswith("https://"):
                dt = pdate(acc)
                ref = asof or pdate(fm2.get("diperiksa", "")) if sk.exists() else None
                if dt is None:
                    E(errs, "DEPLOY", wd, f"{plat}: access date required")
                elif ref and (ref - dt).days > maxage:
                    E(errs, "DEPLOY", wd, f"{plat}: command source is stale; re-verify")
            elif src != "bantuan-cli":
                E(errs, "DEPLOY", wd, f"{plat}: command needs an https source or 'bantuan-cli'")
        if ("A5" in done or rilis):
            if "produksi" not in {r[0] for r in env}:
                E(errs, "DEPLOY", wd, "a produksi environment row is required")
            if len(re.findall(r"^\d+\. \S", clean(sd.get("Urutan", "")), re.M)) < 3:
                E(errs, "DEPLOY", wd, "Urutan needs at least 3 numbered steps")
            if not clean(sd.get("Pemulihan", "")) or not clean(sd.get("Pengawasan biaya", "")):
                E(errs, "DEPLOY", wd, "Pemulihan and Pengawasan biaya required")
            if len(re.findall(r"^- \S", clean(sd.get("Uji asap", "")), re.M)) < 3:
                E(errs, "DEPLOY", wd, "Uji asap needs at least 3 bullets")

    # BUILD
    bf = d / "BUILD.md"
    if need("A5", "BUILD.md") and bf.exists():
        wf = f"{w}/BUILD.md"
        sf = sections(read(bf))
        sl = tbl(errs, wf, sf.get("Irisan", ""), ["ID", "Irisan", "Aliran", "Uji", "Status"])
        gt = tbl(errs, wf, sf.get("Gerbang", ""), ["Gerbang", "Perintah", "Hasil", "Bukti"])
        covered = set()
        for r in sl:
            if not re.fullmatch(r"I\d+", r[0]) or not r[1] or not r[3] or r[4] not in ("todo", "doing", "done"):
                E(errs, "BUILD", wf, f"slice {r[0]!r}: id I<n>, name, test, status todo/doing/done required")
            for f in ids_in(r[2]):
                if flows and f not in flows:
                    E(errs, "BUILD", wf, f"slice {r[0]} references unknown flow {f}")
                covered.add(f)
            if ("A6" in done or rilis) and r[4] != "done":
                E(errs, "BUILD", wf, f"slice {r[0]} not done although A6 is done")
        if ("A5" in done or rilis) and flows:
            for f in flows:
                if f not in covered:
                    E(errs, "BUILD", wf, f"flow {f} has no slice")
        if [r[0] for r in gt] != GATES:
            E(errs, "BUILD", wf, f"Gerbang must list {GATES} in order")
        for r in gt:
            if r[2] not in ("belum", "lulus", "gagal"):
                E(errs, "BUILD", wf, f"gate {r[0]}: result must be belum, lulus, or gagal")
            if ("A7" in done or rilis) and (r[2] != "lulus" or not r[1] or not r[3]):
                E(errs, "BUILD", wf, f"gate {r[0]} must be lulus with command and evidence")

    check_readme(errs, d, w, cap, headroom, "A6" in done or rilis)

    # secrets scan
    for f in sorted(d.rglob("*")):
        if f.is_file() and f.stat().st_size < 1_000_000:
            try:
                text = f.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for i, line in enumerate(text.splitlines(), 1):
                if any(re.search(p, line) for p in SECRETS):
                    E(errs, "SECRET", f"{rel(f, root)}:{i}", "possible secret value; store only names")
    for f in sorted(d.rglob("*.md")):
        if f.name not in ("BRIEF.md", "STACK.md"):
            if read(f).split("\n", 1)[0].strip() != f"<!-- app: {slug} -->":
                E(errs, "ID", rel(f, root), f"first line must be <!-- app: {slug} -->")


def run_all(root, asof=None):
    errs = []
    defaults = load_defaults(root, errs)
    check_repo(root, errs)
    for d in app_dirs(root, errs):
        check_app(root, d, defaults, errs, asof)
    return errs


# ---------------------------------------------------------------- selftest

def _origins_to_operator(a):
    _mod(a / "UX.md", "Asal", lambda t: [r.__setitem__(1, "operator: operator menyebut butir ini secara langsung") for r in t])


def _keb_plain(a):
    _mod(a / "STACK.md", "Kebutuhan", lambda t: [x.__setitem__(2, "operator: kebutuhan lapisan ini disebut operator" if x[1] == "ya" else "tidak ada kebutuhan lapisan ini") for x in t])


def _static(a):
    """Turn the example into a static app: only frontend and ci-cd are needed (no runtime, no data, no API)."""
    for k in ("brief", "backend", "frontend"):
        shutil.rmtree(a / k)
    t = read(a / "BRIEF.md")
    t = re.sub(r"^(brief|backend|frontend)-depth: rinci$", r"\1-depth: ringkas", t, flags=re.M)
    t = re.sub(r"^- (data|runtime): .*\n", "", t, flags=re.M)
    (a / "BRIEF.md").write_text(t, encoding="utf-8")
    _mod(a / "STACK.md", "Kebutuhan", lambda x: [_row(x, "runtime").__setitem__(1, "tidak"), _row(x, "data").__setitem__(1, "tidak")])
    _keb_plain(a)
    _mod(a / "STACK.md", "Komponen", lambda x: [x.remove(y) for y in [z for z in x if z[0] in ("runtime", "data")]])
    _mod(a / "STACK.md", "Kapasitas", lambda x: [x.remove(y) for y in [z for z in x if z[0] != "Permintaan Worker per hari"]])
    _mod(a / "README.md", "Batasan dan estimasi", lambda x: [x.remove(y) for y in [z for z in x if z[0] != "Permintaan Worker per hari"]])
    _origins_to_operator(a)
    _mod(a / "ux/PENGGUNA.md", "Asal", lambda x: [y.__setitem__(1, "operator: operator menyebut butir ini secara langsung") for y in x])
    _mod(a / "UX.md", "Aliran", lambda x: [y.__setitem__(4, "-") for y in x])
    _mod(a / "BLUEPRINT.md", "Data", lambda x: x.clear())
    _mod(a / "BLUEPRINT.md", "API", lambda x: x.clear())
    dp = read(a / "DEPLOY.md")
    dp = "\n".join(l for l in dp.split("\n") if "Cloudflare D1" not in l and "secret put" not in l)
    (a / "DEPLOY.md").write_text(dp.replace("| Cloudflare Workers |", "| Aset statis Cloudflare Workers |"), encoding="utf-8")


def _sub(p, pat, rep, flags=re.M):
    t = read(p)
    n, c = re.subn(pat, rep, t, count=1, flags=flags)
    if c != 1:
        raise SystemExit(f"selftest broken: pattern {pat!r} not found in {p}")
    p.write_text(n, encoding="utf-8")


def _mod(p, heading, fn):
    L = read(p).split("\n")
    i = L.index(f"## {heading}")
    s = next(k for k in range(i + 1, len(L)) if L[k].startswith("|"))
    e = s
    while e < len(L) and L[e].startswith("|"):
        e += 1
    data = [[c.strip() for c in l.strip("|").split("|")] for l in L[s + 2:e]]
    fn(data)
    L[s + 2:e] = ["| " + " | ".join(r) + " |" for r in data]
    p.write_text("\n".join(L), encoding="utf-8")


def _row(data, key, col=0):
    return next(r for r in data if r[col] == key)


def _release(d):
    """Turn the example into a fully released fixture (used as a positive control)."""
    _mod(d / "STATE.md", "Tahap", lambda t: [r.__setitem__(slice(1, 3), ["done", "bukti"]) for r in t])
    _mod(d / "STATE.md", "Keputusan", lambda t: t.append(["K3", "Rilis disetujui", "operator", "2026-12-08"]))
    _mod(d / "BUILD.md", "Irisan", lambda t: [r.__setitem__(4, "done") for r in t])
    _mod(d / "BUILD.md", "Gerbang", lambda t: [r.__setitem__(slice(1, 4), ["perintah", "lulus", "bukti"]) for r in t])
    _sub(d / "BRIEF.md", r"^status: draf$", "status: rilis")


def mutations():
    S, B, U, P, D, F, T = "STACK.md", "BRIEF.md", "UX.md", "BLUEPRINT.md", "DEPLOY.md", "BUILD.md", "STATE.md"
    comp = lambda d, name: next(r for r in d if name in r[1])
    UXS, UXW, UXP, UXE = "ux/SISTEM.md", "ux/WIREFRAME.md", "ux/PENGGUNA.md", "ux/EVALUASI.md"
    return [
        ("stale fact", "FAKTA", lambda r, a: _mod(a / S, "Fakta", lambda t: t[0].__setitem__(4, "2026-01-01"))),
        ("fact without source", "FAKTA", lambda r, a: _mod(a / S, "Fakta", lambda t: t[0].__setitem__(3, "katanya"))),
        ("fact date malformed", "FAKTA", lambda r, a: _mod(a / S, "Fakta", lambda t: t[0].__setitem__(4, "kemarin"))),
        ("component cites unknown fact", "KOMPONEN", lambda r, a: _mod(a / S, "Komponen", lambda t: comp(t, "Workers").__setitem__(4, "tidak-ada-id"))),
        ("hosted component without fact", "KOMPONEN", lambda r, a: _mod(a / S, "Komponen", lambda t: comp(t, "D1").__setitem__(4, "-"))),
        ("cited fact unverified", "FAKTA", lambda r, a: _mod(a / S, "Fakta", lambda t: (t[0].__setitem__(3, "belum-terverifikasi"), t[0].__setitem__(4, "-")))),
        ("zero mode with cost", "BIAYA", lambda r, a: _mod(a / S, "Komponen", lambda t: comp(t, "D1").__setitem__(6, "5"))),
        ("zero mode alert-only control", "BIAYA", lambda r, a: _mod(a / S, "Komponen", lambda t: comp(t, "D1").__setitem__(5, "hanya-peringatan"))),
        ("zero mode paid plan", "BIAYA", lambda r, a: _mod(a / S, "Komponen", lambda t: comp(t, "D1").__setitem__(3, "berbayar"))),
        ("low mode over budget", "BIAYA", lambda r, a: (_sub(a / B, r"^status: draf$", "status: draf\ncost-mode: low\nbudget-usd: 1"),
                                                        _mod(a / S, "Komponen", lambda t: comp(t, "D1").__setitem__(6, "5")))),
        ("peak above the limit", "KAPASITAS", lambda r, a: _mod(a / S, "Kapasitas", lambda t: t[0].__setitem__(1, "150000"))),
        ("tight margin not disclosed in README", "README", lambda r, a: _mod(a / S, "Kapasitas", lambda t: t[0].__setitem__(1, "90000"))),
        ("capacity limit not from fact", "KAPASITAS", lambda r, a: _mod(a / S, "Kapasitas", lambda t: t[0].__setitem__(2, "777777"))),
        ("capacity without fact", "KAPASITAS", lambda r, a: _mod(a / S, "Kapasitas", lambda t: t[0].__setitem__(4, "-"))),
        ("operator-fixed missing", "DITETAPKAN", lambda r, a: _sub(a / B, r"^- data: Cloudflare D1$", "- data: PostgreSQL")),
        ("fixed line malformed", "DITETAPKAN", lambda r, a: _sub(a / B, r"^- data: Cloudflare D1$", "- basis: apa saja")),
        ("screen unreachable", "UX", lambda r, a: _mod(a / U, "Navigasi", lambda t: [t.remove(x) for x in [x for x in t if x[1] == "S3"]])),
        ("screen without galat state", "UX", lambda r, a: _mod(a / U, "Layar", lambda t: t[0].__setitem__(4, "normal, kosong"))),
        ("flow unknown screen", "UX", lambda r, a: _mod(a / U, "Aliran", lambda t: t[0].__setitem__(3, "S9"))),
        ("flow without error path", "UX", lambda r, a: _mod(a / U, "Aliran", lambda t: t[0].__setitem__(5, ""))),
        ("flow too few steps", "UX", lambda r, a: _mod(a / U, "Aliran", lambda t: t[0].__setitem__(2, "buka -> simpan"))),
        ("orphan screen", "UX", lambda r, a: _mod(a / U, "Layar", lambda t: t.append(["S9", "Layar yatim", "tujuan", "elemen", "normal, galat"]))),
        ("flow unknown API", "API", lambda r, a: _mod(a / U, "Aliran", lambda t: t[0].__setitem__(4, "A99"))),
        ("orphan API", "API", lambda r, a: _mod(a / P, "API", lambda t: t.append(["A9", "GET", "/api/yatim", "token", "-", "data", "500"]))),
        ("API bad auth", "API", lambda r, a: _mod(a / P, "API", lambda t: t[0].__setitem__(3, "bebas"))),
        ("API path without slash", "API", lambda r, a: _mod(a / P, "API", lambda t: t[0].__setitem__(2, "api/items"))),
        ("secret name lowercase", "RAHASIA", lambda r, a: _mod(a / P, "Rahasia", lambda t: t[0].__setitem__(0, "akses_token"))),
        ("secret value in file", "SECRET", lambda r, a: _sub(a / D, r"^## Pemulihan\n", lambda m: m.group(0) + "Gunakan postgres://admin:hunter2abc@db.example.com/app\n")),
        ("single-file structure", "STRUKTUR", lambda r, a: _sub(a / P, r"```text\n.*?```", "```text\nindex.js\n```", re.S)),
        ("deploy platform not in stack", "DEPLOY", lambda r, a: _mod(a / D, "Lingkungan", lambda t: t[0].__setitem__(1, "Heroku"))),
        ("deploy command without source", "DEPLOY", lambda r, a: _mod(a / D, "Lingkungan", lambda t: t[0].__setitem__(3, "dari ingatan"))),
        ("deploy stale source", "DEPLOY", lambda r, a: _mod(a / D, "Lingkungan", lambda t: t[0].__setitem__(4, "2025-01-01"))),
        ("no production environment", "DEPLOY", lambda r, a: _mod(a / D, "Lingkungan", lambda t: [x.__setitem__(0, "lokal") for x in t])),
        ("too few smoke checks", "DEPLOY", lambda r, a: _sub(a / D, r"^- .*\n- .*\n", "- satu\n")),
        ("slice unknown flow", "BUILD", lambda r, a: _mod(a / F, "Irisan", lambda t: t[0].__setitem__(2, "U99"))),
        ("flow without slice", "BUILD", lambda r, a: _mod(a / F, "Irisan", lambda t: t.pop())),
        ("gate list altered", "BUILD", lambda r, a: _mod(a / F, "Gerbang", lambda t: t.pop())),
        ("stage out of order", "TAHAP", lambda r, a: _mod(a / T, "Tahap", lambda t: _row(t, "A8").__setitem__(slice(1, 3), ["done", "x"]))),
        ("stage done without evidence", "TAHAP", lambda r, a: _mod(a / T, "Tahap", lambda t: _row(t, "A0").__setitem__(2, ""))),
        ("stage done artifact missing", "TAHAP", lambda r, a: (a / U).unlink()),
        ("K1 missing", "KEP", lambda r, a: _mod(a / T, "Keputusan", lambda t: t.remove(_row(t, "K1")))),
        ("rilis with open gates and no K3", "KEP", lambda r, a: _sub(a / B, r"^status: draf$", "status: rilis")),
        ("rilis with gates not passed", "BUILD", lambda r, a: (_release(a), _mod(a / F, "Gerbang", lambda t: t[1].__setitem__(2, "gagal")))),
        ("K3 by auto", "KEP", lambda r, a: (_release(a), _mod(a / T, "Keputusan", lambda t: _row(t, "K3").__setitem__(2, "auto")))),
        ("invalid setting", "SET", lambda r, a: _sub(a / B, r"^status: draf$", "status: draf\ncost-mode: gratis-selamanya")),
        ("unknown front matter key", "SET", lambda r, a: _sub(a / B, r"^status: draf$", "status: draf\nvendor: x")),
        ("slug mismatch", "ID", lambda r, a: _sub(a / B, r"^slug: .*$", "slug: lain")),
        ("file header mismatch", "ID", lambda r, a: _sub(a / U, r"\A<!-- app: .* -->", "<!-- app: lain -->", 0)),
        ("AGENTS rule removed", "REPO", lambda r, a: _sub(r / "AGENTS.md", r"^.*Never tamper.*\n", "")),
        ("template missing", "REPO", lambda r, a: (r / "templates/UX.md").unlink()),
        ("broken doc link", "REPO", lambda r, a: (r / "README.md").write_text(read(r / "README.md") + "\n[x](nope.md)\n", encoding="utf-8")),
        ("catalog row without URL", "CATALOG", lambda r, a: _sub(r / "catalog/facts.md", r"https://supabase\.com/pricing", "supabase.com", re.M)),
        ("defaults key removed", "REPO", lambda r, a: _sub(r / "config/defaults.md", r"^\| headroom .*\n", "")),
        ("self-run data layer without fact", "KOMPONEN", lambda r, a: _mod(a / S, "Komponen", lambda t: [comp(t, "D1").__setitem__(i, v) for i, v in ((3, "mandiri"), (4, "-"), (5, "tidak-berlaku"))])),
        ("free plan with cost", "BIAYA", lambda r, a: (_sub(a / B, r"^status: draf$", "status: draf\ncost-mode: low\nbudget-usd: 50"), _mod(a / S, "Komponen", lambda t: comp(t, "D1").__setitem__(6, "3")))),
        ("paid plan with zero cost", "BIAYA", lambda r, a: (_sub(a / B, r"^status: draf$", "status: draf\ncost-mode: low\nbudget-usd: 50"), _mod(a / S, "Komponen", lambda t: comp(t, "D1").__setitem__(3, "berbayar")))),
        ("no frontend or runtime", "LAPISAN", lambda r, a: _mod(a / S, "Komponen", lambda t: [t.remove(x) for x in [x for x in t if x[0] in ("frontend", "runtime")]])),
        ("fact number with separators", "FAKTA", lambda r, a: _mod(a / S, "Fakta", lambda t: t[0].__setitem__(2, "100,000"))),
        ("deploy platform substring", "DEPLOY", lambda r, a: _mod(a / D, "Lingkungan", lambda t: t[0].__setitem__(1, "Cloud"))),
        ("loose operator-fixed name", "DITETAPKAN", lambda r, a: _sub(a / B, r"^- data: Cloudflare D1$", "- data: D")),
        ("secret in .env file", "SECRET", lambda r, a: (a / ".env").write_text("API_KEY=abcd1234abcd1234abcd1234\n", encoding="utf-8")),
        ("secret in .dev.vars file", "SECRET", lambda r, a: (a / ".dev.vars").write_text("password: Rahasia123456789012\n", encoding="utf-8")),
        ("K2 by auto in checkpoint mode", "KEP", lambda r, a: _mod(a / T, "Keputusan", lambda t: _row(t, "K2").__setitem__(2, "auto"))),
        ("free component without sign-up fact", "SYARAT", lambda r, a: _mod(a / S, "Komponen", lambda t: comp(t, "D1").__setitem__(4, "cf-d1-read-day, cf-d1-write-day"))),
        ("sign-up phone unverified under no-phone", "SYARAT", lambda r, a: _mod(a / S, "Fakta", lambda t: _row(t, "cf-signup").__setitem__(2, "kartu=tidak;hp=belum-dirinci"))),
        ("sign-up card required under no-card", "SYARAT", lambda r, a: _mod(a / S, "Fakta", lambda t: _row(t, "cf-signup").__setitem__(2, "kartu=ya;hp=tidak"))),
        ("sign-up value malformed", "FAKTA", lambda r, a: _mod(a / S, "Fakta", lambda t: _row(t, "cf-signup").__setitem__(2, "kartu=mungkin"))),
        ("operator confirmation on a limit fact", "FAKTA", lambda r, a: _mod(a / S, "Fakta", lambda t: _row(t, "cf-workers-cpu-ms").__setitem__(3, "operator-konfirmasi"))),
        ("stale operator confirmation", "FAKTA", lambda r, a: _mod(a / S, "Fakta", lambda t: (_row(t, "cf-signup").__setitem__(3, "operator-konfirmasi"), _row(t, "cf-signup").__setitem__(4, "2026-01-01")))),
        ("stack pattern Daftar wrong", "CATALOG", lambda r, a: _sub(r / "catalog/stacks.md", r"^(\| s-cf-full .*?)kartu=tidak;hp=tidak", r"\1kartu=ya;hp=tidak")),
        ("stack pattern unknown fact", "CATALOG", lambda r, a: _sub(r / "catalog/stacks.md", r"cf-d1-db-mb,", "cf-tidak-ada,")),
        ("stack pattern without sign-up fact", "CATALOG", lambda r, a: _sub(r / "catalog/stacks.md", r"gh-signup, ghp-size-gb", "ghp-size-gb")),
        ("catalog sign-up value invalid", "CATALOG", lambda r, a: _sub(r / "catalog/facts.md", r"kartu=tidak;hp=tidak \| https://developers\.cloudflare\.com/fundamentals", "kartu=mungkin | https://developers.cloudflare.com/fundamentals")),
        ("color fails contrast", "KONTRAS", lambda r, a: _mod(a / UXS, "Warna", lambda t: _row(t, "teks-lembut").__setitem__(1, "#B0B8C0"))),
        ("evaluation lulus although contrast fails", "EVAL", lambda r, a: _mod(a / UXS, "Warna", lambda t: _row(t, "teks-lembut").__setitem__(1, "#B0B8C0"))),
        ("stated contrast ratio wrong", "KONTRAS", lambda r, a: _mod(a / UXS, "Kontras", lambda t: t[0].__setitem__(3, "9.00"))),
        ("contrast pair unknown token", "KONTRAS", lambda r, a: _mod(a / UXS, "Kontras", lambda t: t[0].__setitem__(0, "tidak-ada"))),
        ("text color without any pair", "KONTRAS", lambda r, a: _mod(a / UXS, "Kontras", lambda t: t.__setitem__(slice(None), [x for x in t if x[0] != "teks-lembut"]))),
        ("large-text claim without type token", "KONTRAS", lambda r, a: _mod(a / UXS, "Kontras", lambda t: t[0].__setitem__(2, "teks-besar"))),
        ("large-text claim with body token", "KONTRAS", lambda r, a: _mod(a / UXS, "Kontras", lambda t: t[0].__setitem__(2, "teks-besar:badan"))),
        ("invalid hex", "KONTRAS", lambda r, a: _mod(a / UXS, "Warna", lambda t: _row(t, "aksen").__setitem__(1, "biru"))),
        ("body font below 16", "TIPOGRAFI", lambda r, a: _mod(a / UXS, "Tipografi", lambda t: _row(t, "badan").__setitem__(1, "15"))),
        ("spacing not multiple of 4", "JARAK", lambda r, a: _mod(a / UXS, "Jarak", lambda t: _row(t, "j2").__setitem__(1, "6"))),
        ("smallest breakpoint above 320", "TITIK", lambda r, a: _mod(a / UXS, "Titik henti", lambda t: _row(t, "ponsel").__setitem__(1, "360"))),
        ("breakpoints not ascending", "TITIK", lambda r, a: _mod(a / UXS, "Titik henti", lambda t: _row(t, "tablet").__setitem__(1, "200"))),
        ("component unknown token", "KOMP", lambda r, a: _mod(a / UXS, "Komponen", lambda t: _row(t, "tombol").__setitem__(3, "warna-hantu"))),
        ("interactive component without focus state", "KOMP", lambda r, a: _mod(a / UXS, "Komponen", lambda t: _row(t, "tombol").__setitem__(2, "normal, aktif"))),
        ("target below setting", "TARGET", lambda r, a: _mod(a / UXS, "Komponen", lambda t: _row(t, "tautan").__setitem__(4, "30"))),
        ("touch-target setting raised", "TARGET", lambda r, a: _sub(a / B, r"^ux-depth: rinci$", "ux-depth: rinci\ntouch-target: 48")),
        ("unused component", "KOMP", lambda r, a: _mod(a / UXS, "Komponen", lambda t: t.append(["kartu", "tidak", "normal", "teks", "-", "dibaca sebagai kelompok"]))),
        ("motion without reduced-motion rule", "INTERAKSI", lambda r, a: _sub(a / UXS, r"prefers-reduced-motion aktif", "mode hemat aktif")),
        ("interaction bad motion value", "INTERAKSI", lambda r, a: _mod(a / UXS, "Interaksi", lambda t: _row(t, "X2").__setitem__(4, "lambat"))),
        ("screen without wireframe", "WIRE", lambda r, a: _sub(a / UXW, r"## S3 .*\Z", "", re.S | re.M)),
        ("wireframe unknown component", "WIRE", lambda r, a: _sub(a / UXW, r"^Komponen: kolom-isian, tombol, banner-galat$", "Komponen: kolom-isian, tombol, hantu")),
        ("wireframe state mismatch", "WIRE", lambda r, a: _mod(a / UXW, "S1 Daftar belanja", lambda t: t.remove(_row(t, "memuat")))),
        ("wireframe without focus order", "WIRE", lambda r, a: _sub(a / UXW, r"^Urutan fokus: kolom nama.*\n", "")),
        ("wireframe missing breakpoint note", "WIRE", lambda r, a: _sub(a / UXW, r"^- desktop: form selebar.*\n", "")),
        ("wireframe error without text", "WIRE", lambda r, a: _mod(a / UXW, "S2 Tambah atau ubah item", lambda t: _row(t, "galat").__setitem__(2, "-"))),
        ("wireframe block too short", "WIRE", lambda r, a: _sub(a / UXW, r"```text\n\[ Judul: Daftar belanja \].*?```", "```text\n[ x ]\n```", re.S | re.M)),
        ("more than 3 personas", "PENGGUNA", lambda r, a: _mod(a / UXP, "Persona", lambda t: t.extend([["P3", "c", "d", "e"], ["P4", "f", "g", "h"]]))),
        ("task unknown persona", "PENGGUNA", lambda r, a: _mod(a / UXP, "Tugas", lambda t: _row(t, "T1").__setitem__(1, "P9"))),
        ("flow without task", "PENGGUNA", lambda r, a: _mod(a / UXP, "Tugas", lambda t: t.remove(_row(t, "T3")))),
        ("evaluation check missing", "EVAL", lambda r, a: _mod(a / UXE, "Pemeriksaan", lambda t: t.remove(_row(t, "E7")))),
        ("evaluation not lulus though A4 done", "EVAL", lambda r, a: _mod(a / UXE, "Pemeriksaan", lambda t: _row(t, "E5").__setitem__(3, "belum"))),
        ("evaluation lulus without evidence", "EVAL", lambda r, a: _mod(a / UXE, "Pemeriksaan", lambda t: _row(t, "E5").__setitem__(4, ""))),
        ("ux folder missing under rinci", "TAHAP", lambda r, a: shutil.rmtree(a / "ux")),
        ("ux file missing under rinci", "TAHAP", lambda r, a: (a / "ux/EVALUASI.md").unlink()),
        ("ux file header mismatch", "ID", lambda r, a: _sub(a / UXS, r"\A<!-- app: .* -->", "<!-- app: lain -->", 0)),
        ("backend-depth invalid", "SET", lambda r, a: _sub(a / B, r"^backend-depth: rinci$", "backend-depth: dalam")),
        ("page-max invalid", "SET", lambda r, a: _sub(a / B, r"^backend-depth: rinci$", "backend-depth: rinci\npage-max: 0")),
        ("backend folder missing", "TAHAP", lambda r, a: shutil.rmtree(a / "backend")),
        ("backend file missing", "TAHAP", lambda r, a: (a / "backend/API.md").unlink()),
        ("backend template missing", "REPO", lambda r, a: (r / "sub/backend/templates/DATA.md").unlink()),
        ("data column duplicated", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Kolom", lambda t: t.append(list(t[1])))),
        ("data column type unknown", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Kolom", lambda t: t[1].__setitem__(2, "string"))),
        ("data column extra vs blueprint", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Kolom", lambda t: t.append(["item", "catatan", "teks", "tidak"]))),
        ("data primary key unknown", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Kunci", lambda t: t[0].__setitem__(1, "kode"))),
        ("data primary key optional", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Kolom", lambda t: t[0].__setitem__(3, "tidak"))),
        ("data index not a column", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Kunci", lambda t: t[0].__setitem__(2, "warna"))),
        ("data index differs from blueprint", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Kunci", lambda t: t[0].__setitem__(2, "nama"))),
        ("data relation dangling", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Kunci", lambda t: t[0].__setitem__(3, "nama->toko.id"))),
        ("data size arithmetic wrong", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Ukuran", lambda t: t[0].__setitem__(3, "5"))),
        ("data size over capacity", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Ukuran", lambda t: (t[0].__setitem__(1, "500000"), t[0].__setitem__(3, "100")))),
        ("data size entity missing", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Ukuran", lambda t: t.clear())),
        ("data migration not in structure", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Migrasi", lambda t: t[0].__setitem__(0, "9999_hantu.sql"))),
        ("data migration without way back", "DATA", lambda r, a: _mod(a / "backend/DATA.md", "Migrasi", lambda t: t[0].__setitem__(2, ""))),
        ("data backup text too short", "DATA", lambda r, a: _sub(a / "backend/DATA.md", r"^Ekspor database.*$", "Ekspor saja.")),
        ("api contract missing", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Kontrak", lambda t: t.pop())),
        ("api contract unknown id", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Kontrak", lambda t: t[0].__setitem__(0, "A9"))),
        ("api GET not idempotent", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Kontrak", lambda t: t[0].__setitem__(1, "tidak"))),
        ("api POST marked idempotent", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Kontrak", lambda t: t[1].__setitem__(1, "ya"))),
        ("api rate limit malformed", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Kontrak", lambda t: t[0].__setitem__(2, "sering"))),
        ("api list page above page-max", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Kontrak", lambda t: t[0].__setitem__(3, "maks 5000"))),
        ("api list without page", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Kontrak", lambda t: t[0].__setitem__(3, "-"))),
        ("api success code wrong for method", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Kontrak", lambda t: t[0].__setitem__(4, "201"))),
        ("api errors differ from blueprint", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Kontrak", lambda t: t[0].__setitem__(5, "400, 401, 429, 500, 503"))),
        ("api 429 missing", "KONTRAK", lambda r, a: (_mod(a / "backend/API.md", "Kontrak", lambda t: t[0].__setitem__(5, "400, 401, 500")), _sub(a / P, r"\| daftar item \| 400, 401, 429, 500 \|", "| daftar item | 400, 401, 500 |"))),
        ("api 404 missing on parameterized path", "KONTRAK", lambda r, a: (_mod(a / "backend/API.md", "Kontrak", lambda t: t[2].__setitem__(5, "400, 401, 429, 500")), _sub(a / P, r"\| 400, 401, 404, 429, 500 \|", "| 400, 401, 429, 500 |"))),
        ("api input rows missing", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Masukan", lambda t: [t.pop(i) for i in (5, 4, 3)])),
        ("api text input unbounded", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Masukan", lambda t: t[1].__setitem__(4, "wajib diisi"))),
        ("api integer input unbounded", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Masukan", lambda t: t[2].__setitem__(4, "positif"))),
        ("api input duplicated", "KONTRAK", lambda r, a: _mod(a / "backend/API.md", "Masukan", lambda t: t.append(list(t[1])))),
        ("security role credential not a secret", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Peran", lambda t: t[0].__setitem__(2, "TOKEN_LAIN"))),
        ("security no roles", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Peran", lambda t: t.clear())),
        ("security endpoint missing from access", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Akses", lambda t: t.pop(0))),
        ("security object check missing", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Akses", lambda t: t[2].__setitem__(2, "-"))),
        ("security object check on plain path", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Akses", lambda t: t[0].__setitem__(2, "Diperiksa pemiliknya setiap saat"))),
        ("security threat renamed", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Ancaman", lambda t: t[0].__setitem__(1, "BOLA"))),
        ("security threat missing", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Ancaman", lambda t: t.pop())),
        ("security threat control too short", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Ancaman", lambda t: t[3].__setitem__(3, "ada batas"))),
        ("security API4 waived", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Ancaman", lambda t: t[3].__setitem__(2, "tidak-berlaku"))),
        ("security API1 waived", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Ancaman", lambda t: t[0].__setitem__(2, "tidak-berlaku"))),
        ("security wildcard cors", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Kebijakan", lambda t: _row(t, "cors").__setitem__(1, "*"))),
        ("security plain http", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Kebijakan", lambda t: _row(t, "transport").__setitem__(1, "http"))),
        ("security limiter not in stack", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Kebijakan", lambda t: _row(t, "batas-laju").__setitem__(1, "Redis hantu"))),
        ("security secret names differ", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Rahasia", lambda t: t.append(["KUNCI_BARU", "bulanan"]))),
        ("security secret without rotation", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Rahasia", lambda t: t[0].__setitem__(1, ""))),
        ("security logging missing", "AMAN", lambda r, a: _mod(a / "backend/KEAMANAN.md", "Pencatatan", lambda t: [t.pop() for _ in range(2)])),
        ("backend eval row missing", "BEVAL", lambda r, a: _mod(a / "backend/EVALUASI.md", "Pemeriksaan", lambda t: t.pop())),
        ("backend eval belum although A3 done", "BEVAL", lambda r, a: _mod(a / "backend/EVALUASI.md", "Pemeriksaan", lambda t: t[11].__setitem__(3, "belum"))),
        ("backend eval lulus without evidence", "BEVAL", lambda r, a: _mod(a / "backend/EVALUASI.md", "Pemeriksaan", lambda t: t[11].__setitem__(4, ""))),
        ("backend eval lulus against failing check", "BEVAL", lambda r, a: _mod(a / "backend/DATA.md", "Ukuran", lambda t: (t[0].__setitem__(1, "500000"), t[0].__setitem__(3, "100")))),
        ("frontend-depth invalid", "SET", lambda r, a: _sub(a / B, r"^frontend-depth: rinci$", "frontend-depth: penuh")),
        ("frontend folder missing", "TAHAP", lambda r, a: shutil.rmtree(a / "frontend")),
        ("frontend file missing", "TAHAP", lambda r, a: (a / "frontend/EVALUASI.md").unlink()),
        ("frontend template missing", "REPO", lambda r, a: (r / "sub/frontend/templates/EVALUASI.md").unlink()),
        ("route missing for a screen", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Rute", lambda t: t.pop())),
        ("route duplicated", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Rute", lambda t: t.__setitem__(1, [t[0][0], t[1][1], t[1][2]]))),
        ("route bad path", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Rute", lambda t: t[0].__setitem__(0, 'daftar'))),
        ("route public although API needs session", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Rute", lambda t: t[0].__setitem__(2, 'publik'))),
        ("route unknown screen", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Rute", lambda t: t[0].__setitem__(1, 'S9'))),
        ("component file not in structure", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Komponen", lambda t: t[0].__setitem__(0, 'hantu.js'))),
        ("component state not of screen", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Komponen", lambda t: t[1].__setitem__(3, 'normal, galat, memuat'))),
        ("screen state without component", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Komponen", lambda t: t[0].__setitem__(3, 'normal, kosong, galat'))),
        ("component unknown screen", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Komponen", lambda t: t[2].__setitem__(2, 'S8'))),
        ("design component unknown", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Komponen", lambda t: t[1].__setitem__(4, 'kolom-isian, tombol, banner-galat, karusel'))),
        ("interactive design component unused", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Komponen", lambda t: (t[0].__setitem__(4, 'daftar-item, tautan, banner-galat')))),
        ("data row unknown API", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Data", lambda t: t[0].__setitem__(1, 'A9'))),
        ("flow API without call site", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Data", lambda t: t.pop(2))),
        ("trigger invalid", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Data", lambda t: t[0].__setitem__(2, 'sering'))),
        ("polling interval too short", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Data", lambda t: t[0].__setitem__(2, 'interval:5detik'))),
        ("polling on a non-GET API", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Data", lambda t: t[1].__setitem__(2, 'interval:60detik'))),
        ("polling load over capacity", "FRONT", lambda r, a: (_mod(a / "frontend/ARSITEKTUR.md", "Data", lambda t: t[0].__setitem__(2, 'interval:10detik')), _sub(a / B, r"^- pengguna: 6 orang$", "- pengguna: 60 orang"))),
        ("polling without user count", "FRONT", lambda r, a: (_mod(a / "frontend/ARSITEKTUR.md", "Data", lambda t: t[0].__setitem__(2, 'interval:60detik')), _sub(a / B, r"^- pengguna: 6 orang$", "- orang: 6"))),
        ("cache invalid", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Data", lambda t: t[0].__setitem__(3, 'selamanya'))),
        ("cache on a write API", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Data", lambda t: t[2].__setitem__(3, 'sesi'))),
        ("state place invalid", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Status", lambda t: t[0].__setitem__(1, 'awan'))),
        ("credential in local storage without reason", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Status", lambda t: (t[0].__setitem__(1, 'penyimpanan-lokal'), t[0].__setitem__(2, 'praktis')))),
        ("credential row missing", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Status", lambda t: t.pop(0))),
        ("error code missing", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Galat", lambda t: t.pop())),
        ("error code extra", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Galat", lambda t: t.append(['503', 'Banner layanan sedang sibuk coba lagi', 'S1']))),
        ("error on screen without galat state", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Galat", lambda t: t[0].__setitem__(2, 'S1') if False else t[3].__setitem__(2, 'S9'))),
        ("error behavior too short", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Galat", lambda t: t[0].__setitem__(1, 'Pesan'))),
        ("asset file not in structure", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Aset", lambda t: t[0].__setitem__(0, 'hantu.js'))),
        ("assets over budget", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Aset", lambda t: t[1].__setitem__(1, '90'))),
        ("asset size not numeric", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Aset", lambda t: t[1].__setitem__(1, 'besar'))),
        ("lcp above good threshold", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Anggaran", lambda t: _row(t, 'lcp').__setitem__(1, '4000'))),
        ("inp above good threshold", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Anggaran", lambda t: _row(t, 'inp').__setitem__(1, '500'))),
        ("cls above good threshold", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Anggaran", lambda t: _row(t, 'cls').__setitem__(1, '0.25'))),
        ("budget metric missing", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Anggaran", lambda t: t.pop())),
        ("budget source not cwv", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Anggaran", lambda t: _row(t, 'lcp').__setitem__(3, 'operator'))),
        ("support row incomplete", "FRONT", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Dukungan", lambda t: t[0].__setitem__(1, ''))),
        ("frontend eval row missing", "FEVAL", lambda r, a: _mod(a / "frontend/EVALUASI.md", "Pemeriksaan", lambda t: t.pop())),
        ("frontend eval belum although A5 done", "FEVAL", lambda r, a: _mod(a / "frontend/EVALUASI.md", "Pemeriksaan", lambda t: t[9].__setitem__(3, "belum"))),
        ("frontend eval lulus without evidence", "FEVAL", lambda r, a: _mod(a / "frontend/EVALUASI.md", "Pemeriksaan", lambda t: t[9].__setitem__(4, ""))),
        ("frontend eval lulus against failing check", "FEVAL", lambda r, a: _mod(a / "frontend/ARSITEKTUR.md", "Aset", lambda t: t[1].__setitem__(1, "90"))),
        ("diperiksa missing although facts exist", "FAKTA", lambda r, a: _sub(a / S, r"^diperiksa: .*$", "diperiksa:")),
        ("data size over capacity in GB", "DATA", lambda r, a: (_mod(a / S, "Kapasitas", lambda t: (_row(t, "Ukuran database D1").__setitem__(3, "GB"), _row(t, "Ukuran database D1").__setitem__(1, "0.01"))), )),
        ("brief-depth invalid", "SET", lambda r, a: _sub(a / B, r"^brief-depth: rinci$", "brief-depth: penuh")),
        ("brief folder missing", "TAHAP", lambda r, a: shutil.rmtree(a / "brief")),
        ("brief file missing", "TAHAP", lambda r, a: (a / "brief/BEBAN.md").unlink()),
        ("brief template missing", "REPO", lambda r, a: (r / "sub/brief/templates/BEBAN.md").unlink()),
        ("users differ from BRIEF Beban", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Pengguna", lambda t: t[0].__setitem__(2, '7'))),
        ("user id malformed", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Pengguna", lambda t: t[0].__setitem__(0, 'X1'))),
        ("scope without out item", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Lingkup", lambda t: [t.__setitem__(i, t[i][:2] + ['masuk', t[i][3]]) for i in (2, 4)])),
        ("scope out without reason", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Lingkup", lambda t: t[2].__setitem__(3, 'tidak'))),
        ("scope status invalid", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Lingkup", lambda t: t[0].__setitem__(2, 'mungkin'))),
        ("criterion not numeric", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Keberhasilan", lambda t: t[0].__setitem__(2, 'cepat'))),
        ("criterion without measure", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Keberhasilan", lambda t: t[0].__setitem__(4, 'diukur'))),
        ("only one criterion", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Keberhasilan", lambda t: [t.pop() for _ in range(2)])),
        ("cost constraint missing mode", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Kendala", lambda t: t[0].__setitem__(1, 'Biaya sekecil mungkin'))),
        ("constraint kind unknown", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Kendala", lambda t: t[1].__setitem__(0, 'suasana'))),
        ("assumption high impact still open", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Asumsi", lambda t: (t[1].__setitem__(2, 'tinggi'), t[1].__setitem__(4, 'terbuka')))),
        ("assumption fields invalid", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Asumsi", lambda t: t[0].__setitem__(3, 'tebakan'))),
        ("assumptions fewer than BRIEF open items", "LINGKUP", lambda r, a: _mod(a / "brief/LINGKUP.md", "Asumsi", lambda t: [t.pop() for _ in range(3)])),
        ("parameter missing", "BEBAN", lambda r, a: _mod(a / "brief/BEBAN.md", "Parameter", lambda t: t.pop())),
        ("parameter users differ", "BEBAN", lambda r, a: _mod(a / "brief/BEBAN.md", "Parameter", lambda t: t[0].__setitem__(1, '5'))),
        ("parameter source unknown", "BEBAN", lambda r, a: _mod(a / "brief/BEBAN.md", "Parameter", lambda t: t[1].__setitem__(3, 'As9'))),
        ("peak factor below one", "BEBAN", lambda r, a: _mod(a / "brief/BEBAN.md", "Parameter", lambda t: t[1].__setitem__(1, '0.5'))),
        ("action non numeric", "BEBAN", lambda r, a: _mod(a / "brief/BEBAN.md", "Tindakan", lambda t: t[0].__setitem__(2, 'banyak'))),
        ("new rows above written rows", "BEBAN", lambda r, a: _mod(a / "brief/BEBAN.md", "Tindakan", lambda t: t[0].__setitem__(6, '5'))),
        ("total arithmetic wrong", "BEBAN", lambda r, a: _mod(a / "brief/BEBAN.md", "Total", lambda t: t[0].__setitem__(1, '1500'))),
        ("total unit wrong", "BEBAN", lambda r, a: _mod(a / "brief/BEBAN.md", "Total", lambda t: t[4].__setitem__(2, 'GB'))),
        ("total missing", "BEBAN", lambda r, a: _mod(a / "brief/BEBAN.md", "Total", lambda t: t.pop())),
        ("derived metric not in Kapasitas", "BEBAN", lambda r, a: _mod(a / "brief/BEBAN.md", "Turunan", lambda t: t[0].__setitem__(0, 'Metrik Hantu'))),
        ("derived metric wrong unit kind", "BEBAN", lambda r, a: _mod(a / "brief/BEBAN.md", "Turunan", lambda t: t[0].__setitem__(1, 'data'))),
        ("Kapasitas row without derived", "BEBAN", lambda r, a: _mod(a / "brief/BEBAN.md", "Turunan", lambda t: t.pop(1))),
        ("Kapasitas peak below computed load", "BEBAN", lambda r, a: _mod(a / S, "Kapasitas", lambda t: _row(t, "Permintaan Worker per hari").__setitem__(1, "1500"))),
        ("Kapasitas data peak below computed growth", "BEBAN", lambda r, a: _mod(a / S, "Kapasitas", lambda t: _row(t, "Ukuran database D1").__setitem__(1, "40"))),
        ("backend rows below brief growth", "BEBAN", lambda r, a: _mod(a / "backend/DATA.md", "Ukuran", lambda t: (t[0].__setitem__(1, "100000"), t[0].__setitem__(3, "20")))),
        ("backend bytes below brief parameter", "BEBAN", lambda r, a: _mod(a / "backend/DATA.md", "Ukuran", lambda t: (t[0].__setitem__(2, "100"), t[0].__setitem__(3, "25")))),
        ("brief eval row missing", "REVAL", lambda r, a: _mod(a / "brief/EVALUASI.md", "Pemeriksaan", lambda t: t.pop())),
        ("brief eval belum although A0 done", "REVAL", lambda r, a: _mod(a / "brief/EVALUASI.md", "Pemeriksaan", lambda t: t[9].__setitem__(3, "belum"))),
        ("brief eval lulus without evidence", "REVAL", lambda r, a: _mod(a / "brief/EVALUASI.md", "Pemeriksaan", lambda t: t[9].__setitem__(4, ""))),
        ("brief eval lulus against failing check", "REVAL", lambda r, a: _mod(a / "brief/BEBAN.md", "Total", lambda t: t[0].__setitem__(1, "1500"))),
        ("gaps file missing", "TAHAP", lambda r, a: (a / "CELAH.md").unlink()),
        ("gap template missing", "REPO", lambda r, a: (r / "templates/CELAH.md").unlink()),
        ("gap id duplicated", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[1].__setitem__(0, 'C1'))),
        ("gap stage unknown", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[0].__setitem__(1, 'A9'))),
        ("gap text too short", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[0].__setitem__(2, 'tidak jelas'))),
        ("gap kind unknown", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[0].__setitem__(3, 'opini'))),
        ("gap method unknown", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[0].__setitem__(4, 'tebak'))),
        ("intent settled by research", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: (t[0].__setitem__(4, 'riset'), t[0].__setitem__(6, 'https://example.org/a'), t[0].__setitem__(7, '2026-12-08')))),
        ("high impact settled by default", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[3].__setitem__(5, 'tinggi'))),
        ("research without source", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[1].__setitem__(6, '-'))),
        ("research source not https", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[1].__setitem__(6, 'http://contoh.dev/x'))),
        ("high impact research with one host", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[1].__setitem__(5, 'tinggi'))),
        ("research access date missing", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[1].__setitem__(7, '-'))),
        ("research access date in the future", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[1].__setitem__(7, '2027-01-01'))),
        ("research access date stale", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[1].__setitem__(7, '2026-01-01'))),
        ("ask with a source url", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[0].__setitem__(6, 'https://example.org/a'))),
        ("confirmed without decision", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[0].__setitem__(8, 'ya'))),
        ("default without decision", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[3].__setitem__(8, '-'))),
        ("open medium gap in a done stage", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[0].__setitem__(9, 'terbuka'))),
        ("gap status invalid", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t[0].__setitem__(9, 'selesai'))),
        ("gap table emptied without statement", "CELAH", lambda r, a: _mod(a / "CELAH.md", "Daftar", lambda t: t.clear())),
        ("screen origin missing", "ASAL", lambda r, a: _mod(a / "UX.md", "Asal", lambda t: t.pop(0))),
        ("flow origin missing", "ASAL", lambda r, a: _mod(a / "UX.md", "Asal", lambda t: t.pop(4))),
        ("style origin missing", "ASAL", lambda r, a: _mod(a / "UX.md", "Asal", lambda t: t.pop())),
        ("origin item unknown", "ASAL", lambda r, a: _mod(a / "UX.md", "Asal", lambda t: t[0].__setitem__(0, 'S9'))),
        ("origin item duplicated", "ASAL", lambda r, a: _mod(a / "UX.md", "Asal", lambda t: t.append(list(t[0])))),
        ("origin source free text", "ASAL", lambda r, a: _mod(a / "UX.md", "Asal", lambda t: t[0].__setitem__(1, 'umumnya begitu'))),
        ("origin operator too short", "ASAL", lambda r, a: _mod(a / "UX.md", "Asal", lambda t: t[0].__setitem__(1, 'operator: ya'))),
        ("origin scope item unknown", "ASAL", lambda r, a: _mod(a / "UX.md", "Asal", lambda t: t[0].__setitem__(1, 'lingkup:L9'))),
        ("origin scope item out of scope", "ASAL", lambda r, a: _mod(a / "UX.md", "Asal", lambda t: t[0].__setitem__(1, 'lingkup:L3'))),
        ("origin gap unknown", "ASAL", lambda r, a: _mod(a / "UX.md", "Asal", lambda t: t[6].__setitem__(1, 'celah:C9'))),
        ("origin gap is not intent", "ASAL", lambda r, a: _mod(a / "UX.md", "Asal", lambda t: t[6].__setitem__(1, 'celah:C3'))),
        ("persona origin missing", "ASAL", lambda r, a: _mod(a / "ux/PENGGUNA.md", "Asal", lambda t: t.pop())),
        ("persona origin invented", "ASAL", lambda r, a: _mod(a / "ux/PENGGUNA.md", "Asal", lambda t: t[0].__setitem__(1, 'riset pasar'))),
        ("origin table removed from UX.md", "ASAL", lambda r, a: _sub(a / "UX.md", r"^## Asal$", "## Lain")),
        ("README missing after build", "README", lambda r, a: (_release(a), (a / "README.md").unlink())),
        ("README limits not first", "README", lambda r, a: _sub(a / "README.md", r"^## Batasan dan estimasi$", "## Pengantar\n\nSatu dua tiga empat lima enam tujuh delapan sembilan sepuluh kata.\n\n## Batasan dan estimasi")),
        ("README Terpakai wrong", "README", lambda r, a: _mod(a / "README.md", "Batasan dan estimasi", lambda t: t[0].__setitem__(3, "9.9%"))),
        ("README Status wrong", "README", lambda r, a: _mod(a / "README.md", "Batasan dan estimasi", lambda t: t[0].__setitem__(4, "ketat"))),
        ("README metric missing", "README", lambda r, a: _mod(a / "README.md", "Batasan dan estimasi", lambda t: t.pop())),
        ("README Batas differs from STACK", "README", lambda r, a: _mod(a / "README.md", "Batasan dan estimasi", lambda t: t[0].__setitem__(2, "99999"))),
        ("README Bila terlewati too short", "README", lambda r, a: _mod(a / "README.md", "Batasan dan estimasi", lambda t: t[0].__setitem__(5, "-"))),
        ("README introduction too short", "README", lambda r, a: _sub(a / "README.md", r"^Aplikasi ini berjalan.*$", "Singkat.")),
        ("README tight metric not discussed", "README", lambda r, a: (_mod(a / S, "Kapasitas", lambda t: t[0].__setitem__(1, "90000")), _mod(a / "README.md", "Batasan dan estimasi", lambda t: (t[0].__setitem__(1, "90000"), t[0].__setitem__(3, "90.0%"), t[0].__setitem__(4, "ketat"))))),
        ("Kebutuhan layer missing", "KEBUTUHAN", lambda r, a: _mod(a / S, "Kebutuhan", lambda t: t.pop())),
        ("Kebutuhan says tidak but component exists", "KEBUTUHAN", lambda r, a: _mod(a / S, "Kebutuhan", lambda t: _row(t, "data").__setitem__(1, "tidak") or _row(t, "data").__setitem__(2, "tidak ada data yang disimpan"))),
        ("Kebutuhan says ya without component", "KEBUTUHAN", lambda r, a: _mod(a / S, "Kebutuhan", lambda t: _row(t, "storage").__setitem__(1, "ya") or _row(t, "storage").__setitem__(2, "operator: operator ingin penyimpanan berkas"))),
        ("Kebutuhan origin not in scope", "ASAL", lambda r, a: _mod(a / S, "Kebutuhan", lambda t: _row(t, "frontend").__setitem__(2, "lingkup:L4"))),
        ("Kebutuhan tidak reason too short", "KEBUTUHAN", lambda r, a: _mod(a / S, "Kebutuhan", lambda t: _row(t, "cache").__setitem__(2, "x"))),
        ("Kebutuhan tidak cites in-scope item", "KEBUTUHAN", lambda r, a: _mod(a / S, "Kebutuhan", lambda t: _row(t, "auth").__setitem__(2, "lingkup:L1"))),
        ("Kebutuhan layer listed twice", "KEBUTUHAN", lambda r, a: _mod(a / S, "Kebutuhan", lambda t: t.append(list(t[0])))),
        ("Elemen category missing", "ELEMEN", lambda r, a: _mod(a / "ux/SISTEM.md", "Elemen", lambda t: t.pop())),
        ("Elemen unknown id", "ELEMEN", lambda r, a: _mod(a / "ux/SISTEM.md", "Elemen", lambda t: _row(t, "css").__setitem__(1, "e-css-foo"))),
        ("Elemen id of another category", "ELEMEN", lambda r, a: _mod(a / "ux/SISTEM.md", "Elemen", lambda t: _row(t, "css").__setitem__(1, "e-ikon-lucide"))),
        ("Elemen library with polos origin", "ELEMEN", lambda r, a: _mod(a / "ux/SISTEM.md", "Elemen", lambda t: _row(t, "ikon").__setitem__(2, "polos"))),
        ("Elemen operator preference not honored", "ELEMEN", lambda r, a: _mod(a / "ux/SISTEM.md", "Elemen", lambda t: (_row(t, "ikon").__setitem__(1, "e-ikon-svg"), _row(t, "ikon").__setitem__(2, "polos")))),
        ("Elemen requires missing companion", "ELEMEN", lambda r, a: _mod(a / "ux/SISTEM.md", "Elemen", lambda t: (_row(t, "komponen").__setitem__(1, "e-komp-daisyui"), _row(t, "komponen").__setitem__(2, "operator: operator memilih daisyUI")))),
        ("Elemen custom without operator", "ELEMEN", lambda r, a: _mod(a / "ux/SISTEM.md", "Elemen", lambda t: (_row(t, "css").__setitem__(1, "kustom:bulma"), _row(t, "css").__setitem__(2, "polos")))),
        ("Elemen tidak-perlu without reason", "ELEMEN", lambda r, a: _mod(a / "ux/SISTEM.md", "Elemen", lambda t: _row(t, "grafik").__setitem__(2, "x"))),
        ("Elemen library from out-of-scope item", "ELEMEN", lambda r, a: _mod(a / "ux/SISTEM.md", "Elemen", lambda t: (_row(t, "komponen").__setitem__(1, "e-komp-shadcn"), _row(t, "komponen").__setitem__(2, "lingkup:L4")))),
        ("Elemen preference names only the category word", "ELEMEN", lambda r, a: (_sub(a / B, r"^- elemen-ikon: lucide$", "- elemen-ikon: ikon"), _mod(a / "ux/SISTEM.md", "Elemen", lambda t: (_row(t, "ikon").__setitem__(1, "e-ikon-svg"), _row(t, "ikon").__setitem__(2, "operator: operator memilih ikon SVG"))))),
        ("BRIEF element preference too short", "DITETAPKAN", lambda r, a: _sub(a / B, r"^- elemen-ikon: lucide$", "- elemen-ikon: lu")),
        ("BRIEF element category unknown", "DITETAPKAN", lambda r, a: _sub(a / B, r"^- elemen-ikon: lucide$", "- elemen-foo: lucide")),
        ("BRIEF element preference missing from Elemen", "ELEMEN", lambda r, a: _sub(a / B, r"^- elemen-ikon: lucide$", "- elemen-ikon: lucide\n- elemen-css: tailwind")),
        ("catalog elemen file removed", "REPO", lambda r, a: (r / "catalog/elemen.md").unlink()),
        ("catalog elemen category without plain option", "ELEMEN", lambda r, a: _sub(r / "catalog/elemen.md", r"\| e-graf-svg \| grafik \| SVG sebaris buatan sendiri \| tanpa \| - \|", "| e-graf-svg | grafik | SVG sebaris buatan sendiri | cdn | - |")),
        ("catalog elemen cites unknown fact", "ELEMEN", lambda r, a: _sub(r / "catalog/elemen.md", r"el-lucide-license", "el-tidak-ada")),
        ("catalog elemen plain option cites a fact", "ELEMEN", lambda r, a: _sub(r / "catalog/elemen.md", r"\| e-css-polos \| css \| CSS sendiri dengan token dari ux/SISTEM.md \| tanpa \| - \|", "| e-css-polos | css | CSS sendiri dengan token dari ux/SISTEM.md | tanpa | el-tw-play |")),
        ("catalog elemen id prefix wrong", "ELEMEN", lambda r, a: _sub(r / "catalog/elemen.md", r"^\| e-ikon-lucide \|", "| e-css-lucide |")),
        ("static app declares a runtime but has no API rows", "TAHAP", lambda r, a: (_static(a), _mod(a / S, "Kebutuhan", lambda t: (_row(t, "runtime").__setitem__(1, "ya"), _row(t, "runtime").__setitem__(2, "operator: kebutuhan lapisan ini disebut operator"))))),
        ("README template missing", "REPO", lambda r, a: (r / "templates/README.md").unlink()),
        ("ux-depth invalid", "SET", lambda r, a: _sub(a / B, r"^ux-depth: rinci$", "ux-depth: sangat-rinci")),
        ("sub-workflow template missing", "REPO", lambda r, a: (r / "sub/ux/templates/SISTEM.md").unlink()),
        ("stray file in apps", "STRAY", lambda r, a: (r / "apps/catatan.txt").write_text("x", encoding="utf-8")),
    ]


def selftest():
    work = pathlib.Path(tempfile.mkdtemp(prefix="wfa-"))
    n = [0]

    def fresh():
        n[0] += 1
        dst = work / f"r{n[0]}"
        shutil.copytree(SELF, dst, ignore=shutil.ignore_patterns(".git", "qa", "__pycache__"))
        ex = sorted(p for p in (dst / "examples").iterdir() if p.is_dir())
        if not ex:
            raise SystemExit("selftest needs an app in examples/")
        return dst, ex[0]

    fails = []
    r, a = fresh()
    base = run_all(r)
    if base:
        fails.append(("positive control (unmutated)", base[:3]))
    r, a = fresh()
    _release(a)
    rel = run_all(r)
    if rel:
        fails.append(("positive control (released)", rel[:3]))
    r, a = fresh()
    out = work / "outside" / "catatan-belanja"
    shutil.copytree(a, out)
    try:
        check_app(SELF, out, load_defaults(SELF, []), [], datetime.date(2026, 12, 8))
    except Exception as ex:  # noqa: BLE001
        fails.append(("app outside the repository must not crash", [repr(ex)]))
    r, a = fresh()
    _sub(a / "BRIEF.md", r"^status: draf$", "status: draf\nno-phone: no")
    _mod(a / "STACK.md", "Fakta", lambda t: _row(t, "cf-signup").__setitem__(2, "kartu=tidak;hp=belum-dirinci"))
    c3 = run_all(r)
    if c3:
        fails.append(("positive control (no-phone no, phone unknown)", c3[:3]))
    r, a = fresh()
    _mod(a / "STACK.md", "Fakta", lambda t: (_row(t, "cf-signup").__setitem__(3, "operator-konfirmasi"), _row(t, "cf-signup").__setitem__(2, "kartu=tidak;hp=tidak")))
    c4 = run_all(r)
    if c4:
        fails.append(("positive control (operator-confirmed sign-up)", c4[:3]))
    r, a = fresh()
    _sub(a / "BRIEF.md", r"^ux-depth: rinci$", "ux-depth: ringkas")
    shutil.rmtree(a / "ux")
    c5 = run_all(r)
    if c5:
        fails.append(("positive control (ux-depth ringkas without ux folder)", c5[:3]))
    r, a = fresh()
    _mod(a / "ux/SISTEM.md", "Kontras", lambda t: t.append(["garis", "latar", "teks-besar:judul", "3.66"]))
    c6 = run_all(r)
    if c6:
        fails.append(("positive control (large-text pair with qualifying token)", c6[:3]))
    r, a = fresh()
    _sub(a / "BRIEF.md", r"^backend-depth: rinci$", "backend-depth: ringkas")
    shutil.rmtree(a / "backend")
    c7 = run_all(r)
    if c7:
        fails.append(("positive control (backend-depth ringkas without backend folder)", c7[:3]))
    r, a = fresh()
    _sub(a / "BRIEF.md", r"^frontend-depth: rinci$", "frontend-depth: ringkas")
    shutil.rmtree(a / "frontend")
    c8 = run_all(r)
    if c8:
        fails.append(("positive control (frontend-depth ringkas without frontend folder)", c8[:3]))
    r, a = fresh()
    _mod(a / "frontend/ARSITEKTUR.md", "Data", lambda t: t[0].__setitem__(2, "interval:60detik"))
    _mod(a / "README.md", "Batasan dan estimasi", lambda t: (_row(t, "Permintaan Worker per hari").__setitem__(1, "4880"), _row(t, "Permintaan Worker per hari").__setitem__(3, "4.9%")))
    c9 = run_all(r)
    if c9:
        fails.append(("positive control (polling every 60 s within capacity)", c9[:3]))
    r, a = fresh()
    _mod(a / "STACK.md", "Kapasitas", lambda t: (_row(t, "Ukuran database D1").__setitem__(3, "GB"), _row(t, "Ukuran database D1").__setitem__(1, "0.05"), _row(t, "Ukuran database D1").__setitem__(2, "0.5")))
    c10 = [e for e in run_all(r) if e.startswith("[DATA]")]
    if c10:
        fails.append(("positive control (capacity stated in GB, data fits)", c10[:3]))
    r, a = fresh()
    _sub(a / "BRIEF.md", r"^brief-depth: rinci$", "brief-depth: ringkas")
    shutil.rmtree(a / "brief")
    _origins_to_operator(a)
    _mod(a / "ux/PENGGUNA.md", "Asal", lambda t: [x.__setitem__(1, "operator: operator menyebut butir ini secara langsung") for x in t])
    _keb_plain(a)
    c11 = run_all(r)
    if c11:
        fails.append(("positive control (brief-depth ringkas without brief folder)", c11[:3]))
    r, a = fresh()
    _mod(a / "STACK.md", "Kapasitas", lambda t: (_row(t, "Ukuran database D1").__setitem__(3, "GB"), _row(t, "Ukuran database D1").__setitem__(1, "0.05"), _row(t, "Ukuran database D1").__setitem__(2, "0.5")))
    c12 = [e for e in run_all(r) if e.startswith("[BEBAN]")]
    if c12:
        fails.append(("positive control (brief load checked against capacity stated in GB)", c12[:3]))
    r, a = fresh()
    _mod(a / "STACK.md", "Kapasitas", lambda t: t[0].__setitem__(1, "90000"))
    _mod(a / "README.md", "Batasan dan estimasi", lambda t: (t[0].__setitem__(1, "90000"), t[0].__setitem__(3, "90.0%"), t[0].__setitem__(4, "ketat")))
    _sub(a / "README.md", r"^Dengan enam pengguna,", "Permintaan Worker per hari ketat pada skenario ini. Dengan enam pengguna,")
    c13 = run_all(r)
    if c13:
        fails.append(("positive control (tight margin disclosed in README)", c13[:3]))
    r, a = fresh()
    _sub(a / "BRIEF.md", r"^- elemen-ikon: lucide$", "- elemen-ikon: lucide\n- elemen-css: bulma")
    _mod(a / "ux/SISTEM.md", "Elemen", lambda t: (_row(t, "css").__setitem__(1, "kustom:bulma"), _row(t, "css").__setitem__(2, "operator: operator memilih Bulma sendiri")))
    c14 = run_all(r)
    if c14:
        fails.append(("positive control (operator names an element outside the catalog)", c14[:3]))
    r, a = fresh()
    _mod(a / "STACK.md", "Kapasitas", lambda t: t[0].__setitem__(1, "99999"))
    _mod(a / "README.md", "Batasan dan estimasi", lambda t: (t[0].__setitem__(1, "99999"), t[0].__setitem__(3, "100.0%"), t[0].__setitem__(4, "ketat")))
    _sub(a / "README.md", r"^Dengan enam pengguna,", "Permintaan Worker per hari ketat sekali. Dengan enam pengguna,")
    c15 = [e for e in run_all(r) if e.startswith(("[KAPASITAS]", "[README]"))]
    if c15:
        fails.append(("positive control (peak at the limit is disclosed, not blocked)", c15[:3]))
    r, a = fresh()
    _static(a)
    c16 = run_all(r)
    if c16:
        fails.append(("positive control (static app: frontend and ci-cd only)", c16[:3]))
    r, a = fresh()
    _mod(a / "CELAH.md", "Daftar", lambda t: t.clear())
    _sub(a / "CELAH.md", r"^## Daftar$", "Tidak ada celah\n\n## Daftar")
    _origins_to_operator(a)
    c13 = run_all(r)
    if c13:
        fails.append(("positive control (no gaps with an explicit statement)", c13[:3]))
    r, a = fresh()
    _mod(a / "CELAH.md", "Daftar", lambda t: (t[1].__setitem__(5, "tinggi"), t[1].__setitem__(6, "https://developers.cloudflare.com/workers/platform/limits/ https://owasp.org/API-Security/")))
    c14 = run_all(r)
    if c14:
        fails.append(("positive control (high-impact research with two hosts)", c14[:3]))
    ms = mutations()
    for name, code, fn in ms:
        r, a = fresh()
        fn(r, a)
        errs = run_all(r)
        if not any(e.startswith(f"[{code}]") for e in errs):
            fails.append((name, errs[:2]))
    shutil.rmtree(work, ignore_errors=True)
    for name, info in fails:
        print(f"SELFTEST MISS: {name} -> {info}")
    ctl = [f for f in fails if f[0].startswith(("positive", "app outside"))]
    missed = len(fails) - len(ctl)
    print(f"selftest: {len(ms) - missed}/{len(ms)} mutations detected, {19 - len(ctl)}/19 controls pass")
    return not fails


def report(errs, label):
    for e in errs:
        print(e)
    print(f"{label}: {'OK' if not errs else str(len(errs)) + ' finding(s)'}")
    return not errs


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "all"
    if cmd == "app" and len(argv) > 2:
        errs = []
        asof = datetime.date.today()
        if "--asof" in argv:
            i = argv.index("--asof") + 1
            asof = pdate(argv[i]) if i < len(argv) else None
            if asof is None:
                print("--asof needs a valid YYYY-MM-DD date")
                return 2
        d = pathlib.Path(argv[2]).resolve()
        check_app(SELF, d, load_defaults(SELF, errs), errs, asof)
        return 0 if report(errs, "app") else 1
    if cmd == "contrast":
        return run_contrast(argv)
    if cmd == "repo":
        errs = []
        load_defaults(SELF, errs)
        check_repo(SELF, errs)
        return 0 if report(errs, "repo") else 1
    if cmd == "selftest":
        return 0 if selftest() else 1
    if cmd == "all":
        ok = report(run_all(SELF), "all")
        ok = selftest() and ok
        return 0 if ok else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
