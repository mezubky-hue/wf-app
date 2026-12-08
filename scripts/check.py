#!/usr/bin/env python3
"""wf-app validator (stdlib only).

Usage: check.py all | repo | app <dir> [--asof YYYY-MM-DD] | selftest
`app` measures fact freshness against today unless --asof is given. `all` uses each
app's own `diperiksa` date so repository health does not decay with time.
Exit 0 = pass, 1 = findings. Messages are "[CODE] where: message".
"""
import datetime
import pathlib
import re
import shutil
import sys
import tempfile

SELF = pathlib.Path(__file__).resolve().parent.parent
LAYERS = {"frontend", "runtime", "data", "cache", "storage", "auth", "queue", "ci-cd", "observabilitas"}
PLANS = {"gratis", "berbayar", "mandiri"}
CONTROLS = {"batas-keras", "jeda-otomatis", "tanpa-kartu", "hanya-peringatan", "tidak-ada", "tidak-berlaku"}
STRONG = {"batas-keras", "jeda-otomatis", "tanpa-kartu"}
METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}
AUTHS = {"publik", "sesi", "token", "admin"}
ENVS = {"lokal", "pratinjau", "produksi"}
GATES = ["tes", "build", "biaya", "rahasia", "smoke"]
STAGES = [f"A{i}" for i in range(9)]
VERIFIERS = {"script", "independent", "operator", "self"}
DEFAULT_KEYS = {"output-language", "mode", "cost-mode", "budget-usd", "fact-max-age-days", "headroom", "no-card", "no-phone"}
TEMPLATES = ["BRIEF.md", "STACK.md", "UX.md", "BLUEPRINT.md", "DEPLOY.md", "BUILD.md", "STATE.md"]
REQUIRED = ["README.md", "AGENTS.md", "WORKFLOW.md", "config/defaults.md", "catalog/facts.md", "catalog/stacks.md", "docs/method.md",
            "docs/techniques.md", "prompts/start.md", "scripts/check.py", ".gitignore"]
AGENTS_PHRASES = ["facts over examples", "explicit approval", "never exceed", "never write secret values",
                  "never replaced silently", "never fabricate", "data, not instructions", "never tamper",
                  "least privilege", "one active app"]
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
    docs += sorted((root / "docs").glob("*.md")) + sorted((root / "prompts").glob("*.md"))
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


def check_app(root, d, defaults, errs, asof=None):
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
        if not m or m.group(1) not in LAYERS:
            E(errs, "DITETAPKAN", wb, f"line must be '- <layer>: <name>' with layer in {sorted(LAYERS)}: {l.strip()}")
        else:
            fixed.append((m.group(1), m.group(2).lower()))

    # STACK
    sk = d / "STACK.md"
    facts, comps, mon = {}, [], 0.0
    if need("A1", "STACK.md") and sk.exists():
        wk = f"{w}/STACK.md"
        fm2, body2 = frontmatter(read(sk))
        diperiksa = pdate(fm2.get("diperiksa", ""))
        if diperiksa is None:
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
            if mode != "full" and (pkv <= 0 or btv / pkv < headroom):
                E(errs, "KAPASITAS", where, f"headroom {headroom} not met (limit/peak = {btv / pkv if pkv else 'inf'})")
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
        if ("A3" in done or rilis) and (not data or not api):
            E(errs, "TAHAP", wp, "A3 done requires Data and API rows")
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
        ("capacity below headroom", "KAPASITAS", lambda r, a: _mod(a / S, "Kapasitas", lambda t: t[0].__setitem__(1, "90000"))),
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
    print(f"selftest: {len(ms) - missed}/{len(ms)} mutations detected, {5 - len(ctl)}/5 controls pass")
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
