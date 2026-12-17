#!/usr/bin/env python3
"""各サブディレクトリの env.yml を集計して index.html を生成する。

使い方:
    python3 build_index.py            # ./index.html を生成
    python3 build_index.py -o out.html

env.yml の例:
    model: claude-opus-5
    model_file:            # ローカルモデルのファイル/タグ
    params: 30B-A3B        # パラメータ数 (総数-Active)。不明なら空
    open: false            # オープンウェイトなら true、クローズドなら false、不明 (stealth 等) なら空
    provider: anthropic
    harness: claude-code
    date: "2026-09-02 22:18"
    notes: ""
    links: [fixed.html]    # index.html 以外にリンクしたいファイル (任意)
    score: {tier: A, rules: 4, effects: 3, sound: 3, bugs: "", notes: ""}   # SCORING.md
    stats: {time: 1073, gen_time: 917, turns: 22, output_tokens: 77287, tps: 84, sessions: 2}  # collect_stats.py

PyYAML があればそれを使い、無ければ内蔵の簡易パーサ (key: value と - リスト) で読む。
"""
import argparse
import html
import os
import re
import sys
from datetime import datetime

COLUMNS = [
    ("tier", "tier"),
    ("play", ""),
    ("model", "model"),
    ("params", "params"),
    ("provider", "provider"),
    ("harness", "harness"),
    ("time", "time"),
    ("output_tokens", "out tokens"),
    ("tps", "tps"),
    ("size", "index.html"),
]
STATS_KEYS = ("time", "gen_time", "turns", "output_tokens", "tps", "sessions")

SCORE_KEYS = ("tier", "rules", "effects", "sound")
TIER_ORDER = {"S": 5, "A": 4, "B": 3, "C": 2, "F": 1}
# SCORING.md の各段階の短い説明
SCORE_LABELS = {
    "rules": {
        0: "does not start / unplayable",
        1: "fatal bug",
        2: "playable but missing features",
        3: "complete but controls feel off",
        4: "feels right",
    },
    "effects": {
        "NA": "not assessable",
        0: "no effects",
        1: "slight glow",
        2: "clearly visible effects",
        3: "screen explodes",
        4: "changes every 10 lines",
    },
    "sound": {
        "NA": "not assessable",
        0: "silent",
        1: "sound effects but monotonous",
        2: "sound per action, varies on clear",
        3: "has BGM",
        4: "BGM synced with effects",
    },
}


def score_label(key, v):
    if v is None or v == "":
        return None
    sv = str(v).upper()
    k = "NA" if sv == "NA" else (int(v) if str(v).lstrip("-").isdigit() else v)
    desc = SCORE_LABELS.get(key, {}).get(k)
    return f"<b>{key} {esc(sv)}</b>" + (f" {esc(desc)}" if desc else "")


# ---------- YAML 読み込み ----------
def _strip_comment(line):
    out, quote = [], None
    for ch in line:
        if quote:
            out.append(ch)
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            out.append(ch)
        elif ch == "#" and (not out or out[-1].isspace()):
            break
        else:
            out.append(ch)
    return "".join(out).rstrip()


def _scalar(s):
    s = s.strip()
    if not s or s in ("~", "null", "Null", "NULL"):
        return None
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        return s[1:-1]
    if s in ("true", "True"):
        return True
    if s in ("false", "False"):
        return False
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"-?\d+\.\d+", s):
        return float(s)
    return s


def _simple_yaml(text):
    """key: value / - リスト / 1 段のネスト (key:\n  sub: value) を読む簡易パーサ。"""
    data, cur_key = {}, None
    for raw in text.splitlines():
        line = _strip_comment(raw)
        if not line.strip():
            continue
        indented = line[0].isspace()
        if line.lstrip().startswith("- ") and cur_key is not None:
            data.setdefault(cur_key, [])
            if not isinstance(data[cur_key], list):
                data[cur_key] = []
            data[cur_key].append(_scalar(line.lstrip()[2:]))
            continue
        m = re.match(r"^([A-Za-z0-9_\-./]+)\s*:\s*(.*)$", line.strip())
        if not m:
            continue
        key, val = m.group(1), m.group(2)
        if indented and cur_key is not None:
            if not isinstance(data.get(cur_key), dict):
                data[cur_key] = {}
            data[cur_key][key] = _scalar(val)
            continue
        cur_key = key
        data[cur_key] = {} if val == "" else _scalar(val)
        if data[cur_key] == {}:
            data[cur_key] = None  # 空 (ネスト開始 or 空値)。ネストなら後で dict になる
    return data


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    try:
        import yaml  # type: ignore
        return yaml.safe_load(text) or {}
    except ImportError:
        return _simple_yaml(text)


# ---------- 順位付け (RANKING.md) ----------

RANK_LINE = re.compile(r"^\s*([\w.\-]+(?:\s*>\s*[\w.\-]+)+)\s*(?:#.*)?$")


def load_ranking(root):
    """RANKING.md の `a > b > c` 行を (a, b) のペアに展開して返す。"""
    path = os.path.join(root, "RANKING.md")
    pairs = []
    if not os.path.isfile(path):
        return pairs
    for line in open(path, encoding="utf-8"):
        m = RANK_LINE.match(line)
        if not m:
            continue
        names = [x.strip() for x in m.group(1).split(">")]
        pairs += list(zip(names, names[1:]))
    return pairs


def resolve_run(name, rows):
    hits = [r["dir"] for r in rows if r["dir"] == name]
    if not hits:
        hits = [r["dir"] for r in rows if r["dir"].split("-2026")[0] == name]
    if len(hits) > 1:
        print(f"!! RANKING.md: {name} は曖昧 ({', '.join(hits)})。フルネームで書いてください", file=sys.stderr)
        return ""  # 曖昧: 呼び出し側は「不明」とは別に扱う
    return hits[0] if hits else None


def order_rows(rows, pairs):
    """RANKING.md の制約を満たす順に並べ、rank を振る (Kahn 法)。

    制約で決まらないところは tier → rules/effects/sound → date の順。制約は tier をまたいでも有効。"""
    def _num(v):
        try:
            return int(v)
        except (TypeError, ValueError):
            return -1  # NA / 未採点は最後

    def key(r):
        return (
            -TIER_ORDER.get(str(r.get("tier") or "").upper(), 0),
            -_num(r.get("rules")), -_num(r.get("effects")), -_num(r.get("sound")),
            str(r.get("date") or ""),
        )

    by_dir = {r["dir"]: r for r in rows}
    edges = {d: set() for d in by_dir}  # a -> {b}: a を b より上に
    for a, b in pairs:
        ra, rb = resolve_run(a, rows), resolve_run(b, rows)
        if not ra or not rb:
            if ra is None or rb is None:
                print(f"!! RANKING.md: 不明な run: {a if ra is None else b}", file=sys.stderr)
            continue
        edges[ra].add(rb)
    indeg = {d: 0 for d in by_dir}
    for a in edges:
        for b in edges[a]:
            indeg[b] += 1
    out = []
    remaining = set(by_dir)
    while remaining:
        ready = [d for d in remaining if indeg[d] == 0]
        if not ready:  # 循環: 警告して制約を捨てる
            print(f"!! RANKING.md: 循環あり、残りは制約を無視: {sorted(remaining)}", file=sys.stderr)
            ready = list(remaining)
            for d in remaining:
                edges[d] = set()
                indeg[d] = 0
        pick = min(ready, key=lambda d: key(by_dir[d]))
        out.append(by_dir[pick])
        remaining.discard(pick)
        for b in edges[pick]:
            indeg[b] -= 1
    for i, r in enumerate(out, 1):
        r["rank"] = i
    return out


# ---------- 収集 ----------
def collect(root):
    rows = []
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if not os.path.isdir(d) or name.startswith("."):
            continue
        env_path = os.path.join(d, "env.yml")
        has_env = os.path.isfile(env_path)
        env = load_yaml(env_path) if has_env else {}
        if not isinstance(env, dict):
            env = {}
        idx = os.path.join(d, "index.html")
        row = {k: env.get(k) for k, _ in COLUMNS}
        row["date"] = env.get("date")
        row["model_file"] = env.get("model_file")
        raw_open = env.get("open")
        row["open"] = raw_open if isinstance(raw_open, bool) else None
        row["notes"] = env.get("notes")
        score = env.get("score") if isinstance(env.get("score"), dict) else {}
        for k in SCORE_KEYS:
            row[k] = score.get(k)
        row["bugs"] = score.get("bugs")
        row["score_notes"] = score.get("notes")
        stats = env.get("stats") if isinstance(env.get("stats"), dict) else {}
        for k in STATS_KEYS:
            row[k] = stats.get(k)
        row["dir"] = name
        row["has_env"] = has_env
        row["has_index"] = os.path.isfile(idx)
        row["size"] = os.path.getsize(idx) if row["has_index"] else None
        row["has_idea"] = os.path.isfile(os.path.join(d, "IDEA.md"))
        # env.yml の links: に列挙したファイル (fixed.html など) を index.html の横にリンクする
        links = env.get("links")
        if isinstance(links, str):  # 内蔵パーサでは "[a, b]" が文字列で来るので分解する
            links = [x.strip() for x in links.strip("[]").split(",") if x.strip()]
        row["other_html"] = [x for x in (links or []) if isinstance(x, str)]
        row["extra"] = {k: v for k, v in env.items() if k not in row and k not in ("score", "stats", "links", "session")}
        if not has_env and not row["has_index"] and not row["has_idea"]:
            continue  # 無関係なディレクトリ
        rows.append(row)
    return order_rows(rows, load_ranking(root))


# ---------- HTML ----------
CSS = """
:root{--bg:#0f1117;--fg:#e6e8ef;--dim:#9aa3b5;--line:#2a2f3d;--card:#171a23;--ok:#3fb950;--ng:#f85149;--warn:#d29922;--todo:#e3b341}
*{box-sizing:border-box}
body{margin:0;padding:24px;background:var(--bg);color:var(--fg);font:14px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,"Hiragino Sans","Noto Sans JP",sans-serif}
h1{font-size:20px;margin:0 0 4px}
.meta{color:var(--dim);margin-bottom:16px}
.summary{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:20px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px;min-width:140px}
.card .k{color:var(--dim);font-size:12px}.card .v{font-size:18px;font-weight:600}
.card ul{margin:4px 0 0;padding-left:16px;font-size:12px;color:var(--dim)}
.wrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;background:var(--card);border:1px solid var(--line);border-radius:8px}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap;vertical-align:top}
th{cursor:pointer;user-select:none;color:var(--dim);font-weight:600;position:sticky;top:0;background:var(--card)}
th.sorted-asc::after{content:" ▲"}th.sorted-desc::after{content:" ▼"}
tbody.run:hover td{background:#1d2130}
tbody.run tr.main:not(:last-child) td:not(.tier):not(.play){border-bottom:0;padding-bottom:3px}
tbody.run tr.detail td.detail{padding-top:2px;padding-bottom:8px;white-space:normal}
tbody.run.row-open td.tier{box-shadow:inset 3px 0 0 var(--ok)}
tbody.run.row-closed td.tier{box-shadow:inset 3px 0 0 var(--warn)}
tbody.run.row-unknown td.tier{box-shadow:inset 3px 0 0 #4c566a}
td.model{white-space:normal;min-width:220px}
.badge{display:inline-block;margin-left:6px;padding:1px 6px;border-radius:999px;font-size:11px;font-weight:600;line-height:1.4;vertical-align:1px;letter-spacing:.02em}
.badge.open{background:rgba(63,185,80,.14);color:#56d364;border:1px solid rgba(63,185,80,.35)}
.badge.closed{background:rgba(210,153,34,.14);color:var(--warn);border:1px solid rgba(210,153,34,.35)}
.badge.unknown{background:rgba(154,163,181,.1);color:var(--dim);border:1px solid rgba(154,163,181,.25)}
.detail-meta{font-size:12px;color:var(--fg);display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline}
.detail-meta .date{color:var(--dim);font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11px}
.notes{color:var(--dim);font-size:12px;margin-top:2px}
.score{font-size:12px}
.score b{font-weight:700}
td.tier{text-align:center;vertical-align:middle;font-size:28px;font-weight:800;line-height:1;width:48px;padding:6px 8px}
td.play{vertical-align:middle}
a.btn{display:block;width:fit-content;padding:5px 8px;font-size:13px;border-radius:6px;background:#238636;color:#fff;font-weight:600;text-decoration:none;text-align:center;white-space:nowrap}
a.btn:hover{background:#2ea043}
a.btn.alt{margin-top:4px;background:transparent;color:var(--dim);border:1px solid var(--line);font-weight:400;font-size:12px}
a.btn.alt:hover{color:#fff;border-color:#2ea043}
td.tier .rank{display:block;font-size:11px;font-weight:400;color:var(--dim)}
td.tier-S{color:#ff7b72}td.tier-A{color:#d29922}td.tier-B{color:#3fb950}td.tier-C{color:#79b8ff}td.tier-F{color:var(--dim)}
small.sub{color:var(--dim);font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11px}
a{color:#79b8ff;text-decoration:none}a:hover{text-decoration:underline}
.todo{color:var(--todo)}.missing{color:var(--ng)}.empty{color:var(--dim)}
.controls{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:0 0 12px}
input#filter{margin:0;padding:6px 10px;border-radius:6px;border:1px solid var(--line);background:var(--card);color:var(--fg);width:320px}
.open-filter{display:inline-flex;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:var(--card)}
.open-filter button{border:0;border-right:1px solid var(--line);background:transparent;color:var(--dim);padding:6px 10px;font:inherit;font-size:13px;cursor:pointer}
.open-filter button:last-child{border-right:0}
.open-filter button:hover{color:var(--fg);background:#1d2130}
.open-filter button.active{background:#262c3d;color:var(--fg);font-weight:600}
.open-filter button[data-filter="open"].active{background:rgba(63,185,80,.2);color:#56d364}
.open-filter button[data-filter="closed"].active{background:rgba(210,153,34,.2);color:var(--warn)}
.open-filter button[data-filter="unknown"].active{background:rgba(154,163,181,.2);color:var(--fg)}
"""

JS = """
(function(){
  const table=document.querySelector('table');
  const ths=[...table.querySelectorAll('th')];
  ths.forEach((th,i)=>th.addEventListener('click',()=>{
    const asc=!th.classList.contains('sorted-asc');
    ths.forEach(t=>t.classList.remove('sorted-asc','sorted-desc'));
    th.classList.add(asc?'sorted-asc':'sorted-desc');
    const runs=[...table.querySelectorAll('tbody.run')];
    runs.sort((a,b)=>{
      const ca=a.querySelector('tr.main').children[i];
      const cb=b.querySelector('tr.main').children[i];
      const x=ca.dataset.sort??ca.textContent.trim();
      const y=cb.dataset.sort??cb.textContent.trim();
      const nx=parseFloat(x),ny=parseFloat(y);
      const c=(!isNaN(nx)&&!isNaN(ny))?nx-ny:x.localeCompare(y,'ja');
      return asc?c:-c;
    });
    runs.forEach(r=>table.appendChild(r));
  }));
  const f=document.getElementById('filter');
  let openMode='all';
  const applyFilter=()=>{
    const q=f.value.toLowerCase();
    table.querySelectorAll('tbody.run').forEach(r=>{
      const matchOpen=openMode==='all'||r.dataset.open===openMode;
      const matchText=!q||r.textContent.toLowerCase().includes(q);
      r.style.display=(matchOpen&&matchText)?'':'none';
    });
  };
  f.addEventListener('input',applyFilter);
  const btns=[...document.querySelectorAll('.open-filter button')];
  btns.forEach(btn=>btn.addEventListener('click',()=>{
    openMode=btn.dataset.filter;
    btns.forEach(b=>b.classList.toggle('active',b===btn));
    applyFilter();
  }));
})();
"""


def esc(v):
    return html.escape("" if v is None else str(v))


def cell(key, row, rowspan=1):
    v = row.get(key)
    rs = f' rowspan="{rowspan}"' if rowspan > 1 else ""
    if key == "play":
        if not row["has_index"]:
            return f'<td class="play empty"{rs}>-</td>'
        btns = f'<a class="btn" href="{esc(row["dir"])}/index.html">&#9654; Play</a>'
        for f in row.get("other_html") or []:
            btns += f'<a class="btn alt" href="{esc(row["dir"])}/{esc(f)}" title="{esc(f)}">&#9654; {esc(os.path.splitext(f)[0])}</a>'
        return f'<td class="play"{rs}>{btns}</td>'
    if key == "model":
        label = esc(v) or "-"
        if row["has_index"]:
            label = f'<a href="{esc(row["dir"])}/index.html"><b>{label}</b></a>'
        else:
            label = f'<b>{label}</b> <span class="missing">(no index.html)</span>'
        st = open_state(row)
        if st == "open":
            badge = '<span class="badge open" title="Open weights">open</span>'
        elif st == "closed":
            badge = '<span class="badge closed" title="Closed weights">closed</span>'
        else:
            badge = '<span class="badge unknown" title="Open/closed unknown">?</span>'
        return f'<td class="model">{label}{badge}</td>'
    if key in SCORE_KEYS:
        if v is None or v == "":
            cls = "tier empty" if key == "tier" else "empty"
            return f'<td data-sort="{-row["rank"] if key == "tier" else -1}" class="{cls}"{rs}>-</td>'
        sv = str(v).upper()
        if key == "tier":
            return f'<td data-sort="{-row["rank"]}" class="tier tier-{esc(sv)}"{rs}>{esc(sv)}<small class="rank">#{row["rank"]}</small></td>'
        if sv == "NA":
            return '<td data-sort="-0.5" class="empty">NA</td>'
        return f'<td data-sort="{esc(v)}" class="num">{esc(v)}</td>'
    if key == "params":
        if v is None or v == "":
            return '<td data-sort="-1" class="empty">-</td>'
        return f'<td data-sort="{params_sort(v)}" class="params">{esc(v)}</td>'
    if key in ("time", "output_tokens", "tps"):
        if v is None or v == "":
            return '<td data-sort="-1" class="empty">-</td>'
        n = int(v)
        if key == "time":
            gen = row.get("gen_time")
            tip = f' title="generation {fmt_time(int(gen))} / {row.get("turns") or "?"} responses"' if gen is not None else ""
            return f'<td data-sort="{n}" class="num"{tip}>{fmt_time(n)}</td>'
        if key == "output_tokens":
            return f'<td data-sort="{n}" class="num">{n / 1000:.1f}k</td>'
        return f'<td data-sort="{n}" class="num">{n}</td>'
    if key == "size":
        if v is None:
            return '<td data-sort="-1" class="missing">none</td>'
        return f'<td data-sort="{v}">{v/1024:.1f} KB</td>'
    if v is None or v == "":
        return '<td class="empty">-</td>'
    if str(v).upper() == "TODO":
        return f'<td class="todo">{esc(v)}</td>'
    return f"<td>{esc(v)}</td>"


def fmt_time(sec):
    m, s = divmod(int(sec), 60)
    h, m = divmod(m, 60)
    return f"{h}h{m:02d}m" if h else f"{m}m{s:02d}s"


def params_sort(v):
    """'117B-A5B' や '27B' の総パラメータ数 (B 単位) を返す。不明なら -1。"""
    m = re.match(r"\s*([\d.]+)\s*([BM])", str(v or ""), re.I)
    if not m:
        return -1
    n = float(m.group(1))
    return n / 1000 if m.group(2).upper() == "M" else n


def count_by(rows, key):
    c = {}
    for r in rows:
        k = r.get(key) or "-"
        c[k] = c.get(k, 0) + 1
    return sorted(c.items(), key=lambda kv: -kv[1])


def open_state(row):
    v = row.get("open")
    if v is True:
        return "open"
    if v is False:
        return "closed"
    return "unknown"


def detail_html(row):
    meta = []
    if row.get("date"):
        meta.append(f'<span class="date">{esc(row["date"])}</span>')
    parts = [score_label(k, row.get(k)) for k in ("rules", "effects", "sound")]
    parts = [x for x in parts if x]
    if parts:
        meta.append(f'<span class="score">{" · ".join(parts)}</span>')
    mf = row.get("model_file")
    if mf:
        meta.append(f'<small class="sub">{esc(mf)}</small>')
    if row.get("other_html"):
        links = " · ".join(f'<a href="{esc(row["dir"])}/{esc(f)}">{esc(f)}</a>' for f in row["other_html"])
        meta.append(f'<small class="sub">also: {links}</small>')
    meta_line = f'<div class="detail-meta">{"".join(meta)}</div>' if meta else ""
    extra = "".join(f'<div class="notes">{esc(k)}: {esc(x)}</div>' for k, x in row["extra"].items())
    for prefix, val in (("bugs: ", row.get("bugs")), ("", row.get("score_notes"))):
        if val:
            extra += f'<div class="notes">{esc(prefix)}{esc(val)}</div>'
    notes = row.get("notes")
    if notes:
        extra = f'<div class="notes">{esc(notes)}</div>' + extra
    return meta_line + extra


def render(rows, root):
    head = "".join(f'<th{" class=\"sorted-desc\"" if k == "tier" else ""}>{esc(label)}</th>' for k, label in COLUMNS)
    detail_colspan = len(COLUMNS) - 2
    bodies = []
    for r in rows:
        st = open_state(r)
        det = detail_html(r)
        rs = 2 if det else 1
        main_cells = "".join(cell(k, r, rowspan=rs if k in ("tier", "play") else 1) for k, _ in COLUMNS)
        det_tr = f'<tr class="detail"><td class="detail" colspan="{detail_colspan}">{det}</td></tr>' if det else ""
        bodies.append(f'<tbody class="run row-{st}" data-open="{st}"><tr class="main">{main_cells}</tr>{det_tr}</tbody>')
    body = "".join(bodies)

    def card(title, items):
        lis = "".join(f"<li>{esc(k)}: {n}</li>" for k, n in items)
        return f'<div class="card"><div class="k">{esc(title)}</div><ul>{lis}</ul></div>'

    open_counts = {"open": 0, "closed": 0, "unknown": 0}
    for r in rows:
        open_counts[open_state(r)] += 1
    weight_items = [(k, open_counts[k]) for k in ("open", "closed", "unknown") if open_counts[k]]
    filter_btns = [f'<button type="button" class="active" data-filter="all">All ({len(rows)})</button>']
    for k, label in (("open", "Open"), ("closed", "Closed"), ("unknown", "Unknown")):
        if open_counts[k]:
            filter_btns.append(f'<button type="button" data-filter="{k}">{label} ({open_counts[k]})</button>')

    summary = (
        f'<div class="card"><div class="k">runs</div><div class="v">{len(rows)}</div></div>'
        + card("weights", weight_items)
        + card("provider", count_by(rows, "provider"))
        + card("harness", count_by(rows, "harness"))
        + card("tier", sorted(count_by(rows, "tier"), key=lambda kv: -TIER_ORDER.get(str(kv[0]).upper(), 0)))
    )
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>aitest index</title>
<style>{CSS}</style>
</head>
<body>
<h1>aitest index</h1>
<div class="meta">generated {now} · <a href="IDEA.md">IDEA.md</a> · <a href="SCORING.md">SCORING.md</a> · <a href="RANKING.md">RANKING.md</a></div>
<div class="summary">{summary}</div>
<div class="controls"><input id="filter" type="search" placeholder="filter (model, provider, harness ...)"><div class="open-filter" role="group" aria-label="Filter by model weights">{"".join(filter_btns)}</div></div>
<div class="wrap"><table><thead><tr>{head}</tr></thead>{body}</table></div>
<script>{JS}</script>
</body>
</html>
"""


README_START, README_END = "<!-- index:start -->", "<!-- index:end -->"


def update_readme(rows, root):
    """README.md のマーカー間にリンク一覧を書き込む。マーカーが無ければ何もしない。"""
    path = os.path.join(root, "README.md")
    if not os.path.isfile(path):
        return False
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if README_START not in text or README_END not in text:
        return False
    lines = ["| # | model | params | provider | harness | date | time | out tokens | tps | tier | rules | effects | sound |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        name = r.get("model") or r["dir"]
        link = f"[{name}]({r['dir']}/index.html)" if r["has_index"] else f"{name} (no index.html)"
        if r.get("other_html"):
            link += " (" + ", ".join(f"[{f}]({r['dir']}/{f})" for f in r["other_html"]) + ")"
        sc = " | ".join("-" if r.get(k) is None else str(r.get(k)) for k in SCORE_KEYS)
        st = " | ".join([
            fmt_time(r["time"]) if r.get("time") is not None else "-",
            f"{int(r['output_tokens']) / 1000:.1f}k" if r.get("output_tokens") is not None else "-",
            str(r["tps"]) if r.get("tps") is not None else "-",
        ])
        lines.append(f"| {r['rank']} | {link} | {r.get('params') or '-'} | {r.get('provider') or '-'} | {r.get('harness') or '-'} | {r.get('date') or '-'} | {st} | {sc} |")
    before = text[: text.index(README_START) + len(README_START)]
    after = text[text.index(README_END):]
    with open(path, "w", encoding="utf-8") as f:
        f.write(before + "\n" + "\n".join(lines) + "\n" + after)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", nargs="?", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("-o", "--output", help="出力先 (デフォルト: <root>/index.html)")
    args = ap.parse_args()
    rows = collect(args.root)
    out = args.output or os.path.join(args.root, "index.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(render(rows, args.root))
    for r in rows:
        flag = "" if r["has_env"] else "  (env.yml なし)"
        print(f"{str(r.get('model') or '-'):20s} {str(r.get('provider') or '-'):10s} {str(r.get('harness') or '-'):12s}{flag}")
    print(f"-> {os.path.relpath(out)} ({len(rows)} 件)", file=sys.stderr)
    if update_readme(rows, args.root):
        print("-> README.md を更新", file=sys.stderr)


if __name__ == "__main__":
    main()
