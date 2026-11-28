"""Data pack loading, validation, search and optional online update."""
from __future__ import annotations

import json
import math
import re
import urllib.request
from pathlib import Path

from .store import storage_dir

BUNDLED = Path(__file__).resolve().parent.parent / "data" / "pack.json"
UPDATED = lambda: storage_dir() / "pack.json"  # noqa: E731

TYPE_ORDER = ["warning", "alarm", "protection", "fault", "led", "gateway"]
TYPE_LABEL = {"warning": "Warning", "alarm": "Alarm", "protection": "Protection",
              "fault": "Fault", "led": "Symptom / LED", "gateway": "Comms"}
BRAND_LABEL = {"cps": "CPS", "se": "SolarEdge"}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def _vkey(v: str):
    return [int(x) if x.isdigit() else x for x in re.split(r"[.\-]", v)]


def validate(pack: dict) -> None:
    """Raise ValueError if the pack is malformed (used before accepting an update)."""
    if pack.get("schema") != 1:
        raise ValueError("Unsupported data-pack schema")
    for key in ("version", "docs", "models", "faults", "flows", "leds"):  # "articles" is optional
        if key not in pack:
            raise ValueError(f"Data pack missing '{key}'")
    flow_ids = {f["id"] for f in pack["flows"]}
    for f in pack["faults"]:
        for k in ("id", "code", "type", "title", "steps", "src", "models"):
            if k not in f:
                raise ValueError(f"Fault entry missing '{k}'")
        if f.get("flow") and f["flow"] not in flow_ids:
            raise ValueError(f"{f['id']} links unknown guide {f['flow']}")
    for fl in pack["flows"]:
        nodes = fl["nodes"]
        if fl["start"] not in nodes:
            raise ValueError(f"Guide {fl['id']} has no start node")
        for n in nodes.values():
            for o in n.get("options", []):
                if o["to"] not in nodes:
                    raise ValueError(f"Guide {fl['id']} points to missing step {o['to']}")


# ---------------------------------------------------------------- temperature units (mirrors web/src/core.js)
# Manual text quotes °C. In °F mode every temperature is shown in °F with the original in brackets:
# "-30 to +60 °C" -> "-22 to +140 °F (-30 to +60 °C)". "±2 °C" is a tolerance, so it converts without the +32.
_NUM = r"([+\-−]?\d+(?:\.\d+)?)"
TEMP_RE = re.compile(_NUM + r"(\s*(?:to|–)\s*)" + _NUM + r"\s?°C|±\s?(\d+(?:\.\d+)?)\s?°C|" + _NUM + r"\s?°C")


def c2f(c: float) -> float:
    return c * 9 / 5 + 32


def f2c(f: float) -> float:
    return (f - 32) * 5 / 9


def f_num(x: float, plus: bool = False) -> str:
    r = math.floor(x * 10 + 0.5) / 10                      # same rounding as JS Math.round
    s = str(int(math.floor(r + 0.5))) if abs(r - math.floor(r + 0.5)) < 1e-9 else f"{r:.1f}"
    return ("+" if plus and r >= 0 else "") + s


def _pnum(s: str) -> float:
    return float(s.replace("−", "-", 1))


def temp_text(s, use_f: bool = True):
    if not use_f or not isinstance(s, str) or "°C" not in s:
        return s

    def rep(m):
        a, sep, b, tol, one = m.groups()
        if a is not None:
            return f"{f_num(c2f(_pnum(a)), a.startswith('+'))}{sep}{f_num(c2f(_pnum(b)), b.startswith('+'))} °F ({m.group(0)})"
        if tol is not None:
            return f"±{f_num(_pnum(tol) * 1.8)} °F ({m.group(0)})"
        return f"{f_num(c2f(_pnum(one)), one.startswith('+'))} °F ({m.group(0)})"
    return TEMP_RE.sub(rep, s)


def localize_temps(o, use_f: bool = True):
    """Deep copy of the pack with every string run through temp_text."""
    if isinstance(o, str):
        return temp_text(o, use_f)
    if isinstance(o, list):
        return [localize_temps(x, use_f) for x in o]
    if isinstance(o, dict):
        return {k: localize_temps(v, use_f) for k, v in o.items()}
    return o


class Pack:
    def __init__(self, raw0: dict, source: str, use_f: bool = False):
        raw = localize_temps(raw0) if use_f else raw0   # display copy; raw0 stays as published
        self.raw = raw0
        self.source = source
        self.version = raw["version"]
        self.docs = raw["docs"]
        self.models = {m["id"]: m for m in raw["models"]}
        self.model_list = raw["models"]
        self.faults = {f["id"]: f for f in raw["faults"]}
        self.fault_list = raw["faults"]
        self.flows = {f["id"]: f for f in raw["flows"]}
        self.flow_list = raw["flows"]
        self.leds = raw["leds"]
        self.article_list = raw.get("articles", [])
        self.articles = {a["id"]: a for a in self.article_list}
        self._index = [(f, self._blob(f)) for f in self.fault_list]

    # ---------- model / brand filter ("all", a model id, or "brand:cps" / "brand:se")
    def matches(self, models, sel: str) -> bool:
        if sel == "all" or not models:
            return True
        if sel.startswith("brand:"):
            b = sel.split(":", 1)[1]
            return any(self.models.get(m, {}).get("brand") == b for m in models)
        return sel in models

    def brand_of(self, models) -> str:
        brands = {self.models[m].get("brand") for m in models if m in self.models}
        return brands.pop() if len(brands) == 1 else "multi"

    @staticmethod
    def _blob(f):
        return " ".join([f["code"], f.get("alias", ""), f["title"], f.get("keywords", ""),
                         f.get("definition", ""), " ".join(f.get("causes", []))]).lower()

    # ---------- citations
    def cite(self, src: dict, page: int | None = None) -> str:
        doc = self.docs.get(src["doc"], {})
        p = page or src.get("page")
        parts = [doc.get("short") or doc.get("title", src["doc"])]
        if src.get("table") or src.get("sec"):
            parts.append(src.get("table") or src["sec"])
        if p:
            off = doc.get("pdf_offset", 0)
            parts.append(f"p.{p}" + (f" (PDF {p + off})" if off else ""))
        elif doc.get("rev"):
            parts.append(doc["rev"])
        return " · ".join(parts)

    def doc_url(self, src: dict):
        return self.docs.get(src.get("doc"), {}).get("url")

    # ---------- search
    def search(self, query: str, model: str = "all", ftype: str = "all"):
        q = query.strip().lower()
        out = []
        for f, blob in self._index:
            if not self.matches(f["models"], model):
                continue
            if ftype != "all" and f["type"] != ftype:
                continue
            if not q:
                out.append((0, f))
                continue
            score = self._score(q, f, blob)
            if score > 0:
                out.append((score, f))
        if q:
            out.sort(key=lambda t: -t[0])
        else:
            out.sort(key=lambda t: (TYPE_ORDER.index(t[1]["type"]), t[1]["code"].lower()))
        return [f for _, f in out]

    @staticmethod
    def _score(q: str, f: dict, blob: str) -> int:
        code = f["code"].lower()
        alias = f.get("alias", "").lower()
        score = 0
        if q == code or q == alias:
            score += 100
        elif code.startswith(q) or alias.startswith(q):
            score += 60
        elif q in code or q in alias:
            score += 40
        # numeric: "90" matches Protect0090 / Fault0090
        if q.isdigit():
            nums = [int(n) for n in re.findall(r"\d+", f["code"] + " " + alias)]
            if int(q) in nums:
                score += 80
        words = [w for w in re.split(r"\s+", q) if w]
        hits = sum(1 for w in words if w in blob)
        if words and hits == len(words):
            score += 20 + 5 * hits
            if any(w in f["title"].lower() for w in words):
                score += 10
        return score


def load_pack(use_f: bool = False) -> Pack:
    bundled = json.loads(BUNDLED.read_text(encoding="utf-8"))
    upd = UPDATED()
    if upd.exists():
        try:
            raw = json.loads(upd.read_text(encoding="utf-8"))
            validate(raw)
            if _vkey(raw["version"]) > _vkey(bundled["version"]):
                return Pack(raw, "downloaded", use_f)
        except Exception:
            pass  # fall back to the bundled pack if the download is unusable
    return Pack(bundled, "bundled", use_f)


def fetch_update(url: str, current_version: str, timeout: float = 10.0) -> tuple[bool, str]:
    """Download a newer pack.json from `url`. Returns (installed, message). Blocking - run in a thread."""
    if not url.lower().startswith(("https://", "http://")):
        return False, "Update URL must start with https://"
    req = urllib.request.Request(url, headers={"User-Agent": "CPS-Troubleshooter"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = json.loads(r.read().decode("utf-8"))
    validate(raw)
    if _vkey(raw["version"]) <= _vkey(current_version):
        return False, f"Already up to date (v{current_version})"
    target = UPDATED()
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(raw, ensure_ascii=False), encoding="utf-8")
    tmp.replace(target)
    return True, f"Installed data pack v{raw['version']}"
