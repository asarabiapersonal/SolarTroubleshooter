"""Read monitoring-portal exports (CSV / TSV, Excel .xlsx, Excel 97-2003 .xls, HTML tables saved as .xls)
and pull out per-MPPT DC voltage / current, AC power, irradiance and temperatures.

Standard library only. web/src/monimport.js is an exact port; tools/check_monimport_js.py compares the two.

    table = read_table(data, name)          # {"rows": [[cell, ...], ...], "kind": "csv" | "xlsx" | "xls" | "html"}
    det = detect(table["rows"])             # which column holds what (raises ValueError if no DC V / I columns)
    recs = records(table["rows"], det, dev) # one record per time row with data, for device dev
    cmp = compare(recs, plan)               # MPPT-to-MPPT comparison (no irradiance needed)
    rd = apply_rec(rec, n_mppt)             # values to drop into the Performance check readings
"""
from __future__ import annotations

import datetime as _dt
import re
import struct
import zlib

MAX_CELLS = 2_000_000

# ------------------------------------------------------------------ helpers

_ENT = {"lt": "<", "gt": ">", "amp": "&", "quot": '"', "apos": "'", "nbsp": " "}


def unescape(s: str) -> str:
    def rep(m):
        e = m.group(1)
        if e[0] == "#":
            try:
                code = int(e[2:], 16) if e[1] in "xX" else int(e[1:])
                return chr(code) if 0 < code < 0x110000 else ""
            except ValueError:
                return m.group(0)
        return _ENT.get(e, m.group(0))
    return re.sub(r"&(#[xX][0-9a-fA-F]+|#[0-9]+|[a-zA-Z]+);", rep, s)


_NUM = re.compile(r"-?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?")


def num(v, dec_comma=False):
    """Cell -> float or None."""
    if v is None:
        return None
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v) if v == v else None
    s = str(v).strip().replace(" ", "").replace(" ", "")
    if s == "":
        return None
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", s) and not dec_comma:
        s = s.replace(",", "")
    elif re.fullmatch(r"-?\d*,\d+", s) and dec_comma:
        s = s.replace(",", ".")
    if not _NUM.fullmatch(s):
        return None
    return float(s)


def excel_date(v: float) -> str:
    """Excel serial day number (1900 system) -> 'YYYY-MM-DD HH:MM[:SS]' or 'HH:MM' for a time of day only."""
    days = int(v // 1)
    secs = int((v - days) * 86400 + 0.5)
    if secs >= 86400:
        days, secs = days + 1, secs - 86400
    hh, mm, ss = secs // 3600, (secs % 3600) // 60, secs % 60
    tm = f"{hh:02d}:{mm:02d}" + (f":{ss:02d}" if ss else "")
    if days == 0:
        return tm
    d = _dt.date(1899, 12, 30) + _dt.timedelta(days=days)
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d} {tm}"


def decode_text(data: bytes) -> str:
    if data[:3] == b"\xef\xbb\xbf":
        return data[3:].decode("utf-8", errors="replace")
    if data[:2] == b"\xff\xfe":
        return data[2:].decode("utf-16-le", errors="replace")
    if data[:2] == b"\xfe\xff":
        return data[2:].decode("utf-16-be", errors="replace")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


# ------------------------------------------------------------------ CSV / TSV / HTML

def parse_csv(text: str):
    lines = [ln for ln in text.split("\n")[:20] if ln.strip()]
    first = lines[0] if lines else ""
    best, delim = -1, ","
    for d in [",", ";", "\t", "|"]:
        c = first.count(d)
        if c > best:
            best, delim = c, d
    rows, row, cell, q, i, n = [], [], [], False, 0, len(text)
    while i < n:
        ch = text[i]
        if q:
            if ch == '"':
                if i + 1 < n and text[i + 1] == '"':
                    cell.append('"')
                    i += 1
                else:
                    q = False
            else:
                cell.append(ch)
        elif ch == '"':
            q = True
        elif ch == delim:
            row.append("".join(cell))
            cell = []
        elif ch == "\n" or ch == "\r":
            if ch == "\r" and i + 1 < n and text[i + 1] == "\n":
                i += 1
            row.append("".join(cell))
            cell = []
            rows.append(row)
            row = []
        else:
            cell.append(ch)
        i += 1
    if cell or row:
        row.append("".join(cell))
        rows.append(row)
    return rows, delim == ";"


def parse_html(text: str):
    rows = []
    for tr in re.findall(r"<tr\b[^>]*>(.*?)</tr>", text, re.I | re.S):
        cells = re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", tr, re.I | re.S)
        rows.append([unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in cells])
    return rows


# ------------------------------------------------------------------ XLSX (zip + XML)

def _u16(b, o):
    return b[o] | (b[o + 1] << 8)


def _u32(b, o):
    return (b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (b[o + 3] << 24)) & 0xFFFFFFFF


def unzip(data: bytes) -> dict:
    """name -> (method, compressed bytes)."""
    eocd = -1
    for p in range(len(data) - 22, max(-1, len(data) - 22 - 65557), -1):
        if _u32(data, p) == 0x06054B50:
            eocd = p
            break
    if eocd < 0:
        raise ValueError("The file looks like an .xlsx but its zip directory is damaged.")
    count, off = _u16(data, eocd + 10), _u32(data, eocd + 16)
    out = {}
    for _ in range(count):
        if off + 46 > len(data) or _u32(data, off) != 0x02014B50:
            break
        method, csize = _u16(data, off + 10), _u32(data, off + 20)
        nlen, elen, clen = _u16(data, off + 28), _u16(data, off + 30), _u16(data, off + 32)
        lho = _u32(data, off + 42)
        name = data[off + 46:off + 46 + nlen].decode("utf-8", errors="replace")
        start = lho + 30 + _u16(data, lho + 26) + _u16(data, lho + 28)
        out[name] = (method, data[start:start + csize])
        off += 46 + nlen + elen + clen
    return out


def _inflate(entry) -> str:
    method, raw = entry
    if method == 0:
        b = raw
    elif method == 8:
        b = zlib.decompress(raw, -15)
    else:
        raise ValueError("Unsupported compression inside the .xlsx file.")
    return b.decode("utf-8", errors="replace")


def _attrs(s: str) -> dict:
    return {k: v for k, v in re.findall(r'([\w:.-]+)\s*=\s*"([^"]*)"', s)}


def _col_index(ref: str) -> int:
    n = 0
    for ch in ref:
        if "A" <= ch <= "Z":
            n = n * 26 + (ord(ch) - 64)
        elif "a" <= ch <= "z":
            n = n * 26 + (ord(ch) - 96)
        else:
            break
    return n - 1


def _texts(xml: str) -> str:
    xml = re.sub(r"<(?:\w+:)?rPh\b.*?</(?:\w+:)?rPh>", "", xml, flags=re.S)
    return "".join(unescape(t) for t in re.findall(r"<(?:\w+:)?t\b[^>]*>(.*?)</(?:\w+:)?t>", xml, re.S))


def parse_xlsx(data: bytes):
    z = unzip(data)
    sheet = None
    if "xl/workbook.xml" in z and "xl/_rels/workbook.xml.rels" in z:
        wb, rels = _inflate(z["xl/workbook.xml"]), _inflate(z["xl/_rels/workbook.xml.rels"])
        rid = None
        for s in re.findall(r"<(?:\w+:)?sheet\b([^>]*)/?>", wb):
            a = _attrs(s)
            if a.get("state", "visible") == "visible":
                rid = next((v for k, v in a.items() if k.endswith(":id")), None)
                break
        for r in re.findall(r"<(?:\w+:)?Relationship\b([^>]*)/?>", rels):
            a = _attrs(r)
            if a.get("Id") == rid:
                t = a.get("Target", "")
                sheet = t[1:] if t.startswith("/") else "xl/" + t
                break
    if sheet not in z:
        ws = sorted(k for k in z if k.startswith("xl/worksheets/") and k.endswith(".xml"))
        if not ws:
            raise ValueError("No worksheet found in the .xlsx file.")
        sheet = ws[0]
    sst = []
    if "xl/sharedStrings.xml" in z:
        sst = [_texts(si) for si in re.findall(r"<(?:\w+:)?si\b[^>]*>(.*?)</(?:\w+:)?si>", _inflate(z["xl/sharedStrings.xml"]), re.S)]
    xml = _inflate(z[sheet])
    cells = {}
    rmax = cmax = -1
    r_prev = -1
    for ra, body in re.findall(r"<(?:\w+:)?row\b([^>]*?)(?:/>|>(.*?)</(?:\w+:)?row>)", xml, re.S):
        a = _attrs(ra)
        r = int(a["r"]) - 1 if a.get("r", "").isdigit() else r_prev + 1
        r_prev = r
        c_prev = -1
        for ca, cb in re.findall(r"<(?:\w+:)?c\b([^>]*?)(?:/>|>(.*?)</(?:\w+:)?c>)", body or "", re.S):
            a = _attrs(ca)
            c = _col_index(a["r"]) if a.get("r") else c_prev + 1
            c_prev = c
            t = a.get("t", "n")
            vm = re.search(r"<(?:\w+:)?v\b[^>]*>(.*?)</(?:\w+:)?v>", cb or "", re.S)
            v = unescape(vm.group(1)) if vm else None
            if t == "s":
                val = sst[int(v)] if v is not None and v.strip().isdigit() and int(v) < len(sst) else None
            elif t == "inlineStr":
                val = _texts(cb or "")
            elif t in ("str", "d"):
                val = v
            elif t == "b":
                val = None
            elif t == "e":
                val = None
            else:
                val = num(v)
            if val is None or val == "":
                continue
            cells[(r, c)] = val
            rmax, cmax = max(rmax, r), max(cmax, c)
            if len(cells) > MAX_CELLS:
                raise ValueError("The spreadsheet is too large to import.")
    return _grid(cells, rmax, cmax)


def _grid(cells, rmax, cmax):
    rows = [[None] * (cmax + 1) for _ in range(rmax + 1)]
    for (r, c), v in cells.items():
        rows[r][c] = v
    return rows


# ------------------------------------------------------------------ XLS (OLE compound file + BIFF8)

def _cfb_stream(data: bytes) -> bytes:
    if len(data) < 512:
        raise ValueError("The .xls file is too short.")
    ss = 1 << _u16(data, 0x1E)
    ms = 1 << _u16(data, 0x20)
    if ss not in (512, 4096) or ms != 64:
        raise ValueError("The .xls file header is damaged.")
    nfat, dir_start, cutoff = _u32(data, 0x2C), _u32(data, 0x30), _u32(data, 0x38)
    minifat_start, difat_start, ndifat = _u32(data, 0x3C), _u32(data, 0x44), _u32(data, 0x48)
    nsec = (len(data) - ss) // ss + 1
    limit = nsec + 8

    def sector(s):
        o = (s + 1) * ss
        return data[o:o + ss]

    difat = [_u32(data, 0x4C + 4 * k) for k in range(109)]
    s, guard = difat_start, 0
    while s < 0xFFFFFFFA and guard < ndifat and guard < limit:
        b = sector(s)
        k = ss // 4 - 1
        difat += [_u32(b, 4 * j) for j in range(k)]
        s = _u32(b, 4 * k)
        guard += 1
    fat = []
    for fs in difat[:nfat]:
        if fs >= 0xFFFFFFFA:
            continue
        b = sector(fs)
        fat += [_u32(b, 4 * j) for j in range(len(b) // 4)]

    def chain(start, table):
        out, s = [], start
        while s < 0xFFFFFFFA and s < len(table) and len(out) <= limit * (ss // 64):
            out.append(s)
            s = table[s]
        return out

    def read(start):
        return b"".join(sector(x) for x in chain(start, fat))

    d = read(dir_start)
    entries = []
    for o in range(0, len(d) - 127, 128):
        nl = _u16(d, o + 64)
        name = d[o:o + max(0, min(nl, 64) - 2)].decode("utf-16-le", errors="replace")
        entries.append((name, d[o + 66], _u32(d, o + 116), _u32(d, o + 120)))
    if not entries:
        raise ValueError("The .xls file has no directory.")
    wb = next((e for e in entries if e[1] == 2 and e[0].lower() in ("workbook", "book")), None)
    if not wb:
        raise ValueError("No workbook found inside the .xls file.")
    if wb[0].lower() == "book":
        raise ValueError("This is an old Excel 5/95 file - open it in Excel and save as .xlsx or .csv.")
    if wb[3] < cutoff:
        root = entries[0]
        mini = read(root[2])
        mfb = read(minifat_start)
        minifat = [_u32(mfb, 4 * j) for j in range(len(mfb) // 4)]
        out = b"".join(mini[x * 64:(x + 1) * 64] for x in chain(wb[2], minifat))
    else:
        out = read(wb[2])
    return out[:wb[3]]


def _xl_string(b, o, cch_size=2):
    """BIFF8 XLUnicodeString at o -> (text, next offset)."""
    n = _u16(b, o) if cch_size == 2 else b[o]
    o += cch_size
    fl = b[o]
    o += 1
    if fl & 1:
        return b[o:o + 2 * n].decode("utf-16-le", errors="replace"), o + 2 * n
    return b[o:o + n].decode("latin-1"), o + n


def _rk(v):
    if v & 2:
        x = v >> 2
        if x & 0x20000000:
            x -= 0x40000000
        x = float(x)
    else:
        x = struct.unpack("<d", struct.pack("<Q", (v & 0xFFFFFFFC) << 32))[0]
    return x / 100 if v & 1 else x


def _sst(chunks):
    out = []
    if not chunks or len(chunks[0]) < 8:
        return out
    total = _u32(chunks[0], 4)
    ci, pos = 0, 8

    def nxt():
        nonlocal ci, pos
        ci += 1
        pos = 0
        return ci < len(chunks)

    def skip(k):
        nonlocal pos
        while k > 0:
            if pos >= len(chunks[ci]):
                if not nxt():
                    return
            t = min(k, len(chunks[ci]) - pos)
            pos += t
            k -= t

    while len(out) < total:
        if pos + 3 > len(chunks[ci]):
            if not nxt():
                break
        b = chunks[ci]
        n, fl = _u16(b, pos), b[pos + 2]
        pos += 3
        rt = sz = 0
        if fl & 8:
            rt = _u16(b, pos)
            pos += 2
        if fl & 4:
            sz = _u32(b, pos)
            pos += 4
        wide = fl & 1
        parts = []
        while n > 0:
            if pos >= len(chunks[ci]):
                if not nxt():
                    break
                wide = chunks[ci][0] & 1
                pos = 1
            b = chunks[ci]
            w = 2 if wide else 1
            take = min(n, (len(b) - pos) // w)
            if take <= 0:
                pos = len(b)
                continue
            seg = b[pos:pos + take * w]
            parts.append(seg.decode("utf-16-le", errors="replace") if wide else seg.decode("latin-1"))
            pos += take * w
            n -= take
        out.append("".join(parts))
        skip(4 * rt + sz)
    return out


def parse_xls(data: bytes):
    wb = _cfb_stream(data)
    recs, p = [], 0
    while p + 4 <= len(wb):
        t, ln = _u16(wb, p), _u16(wb, p + 2)
        recs.append((p, t, wb[p + 4:p + 4 + ln]))
        p += 4 + ln
    if not recs or recs[0][1] != 0x0809 or _u16(recs[0][2], 0) != 0x0600:
        raise ValueError("This .xls is not an Excel 97-2003 workbook - open it in Excel and save as .xlsx or .csv.")
    sst, sheet_off = [], None
    i = 0
    while i < len(recs):
        _, t, b = recs[i]
        if t == 0x0085 and len(b) >= 6:
            if b[5] == 0 and (sheet_off is None) and (b[4] & 3) == 0:
                sheet_off = _u32(b, 0)
        elif t == 0x00FC:
            chunks = [b]
            while i + 1 < len(recs) and recs[i + 1][1] == 0x003C:
                i += 1
                chunks.append(recs[i][2])
            sst = _sst(chunks)
        elif t == 0x000A:
            break
        i += 1
    if sheet_off is None:
        raise ValueError("No worksheet found in the .xls file.")
    start = next((k for k, r in enumerate(recs) if r[0] == sheet_off), None)
    if start is None:
        raise ValueError("The .xls worksheet could not be found.")
    cells = {}
    rmax = cmax = -1
    pending = None

    def put(r, c, v):
        nonlocal rmax, cmax
        if v is None or v == "":
            return
        cells[(r, c)] = v
        rmax, cmax = max(rmax, r), max(cmax, c)

    for _, t, b in recs[start + 1:]:
        if t == 0x000A:
            break
        if t == 0x00FD and len(b) >= 10:
            k = _u32(b, 6)
            put(_u16(b, 0), _u16(b, 2), sst[k] if k < len(sst) else None)
        elif t == 0x0203 and len(b) >= 14:
            put(_u16(b, 0), _u16(b, 2), struct.unpack("<d", b[6:14])[0])
        elif t == 0x027E and len(b) >= 10:
            put(_u16(b, 0), _u16(b, 2), _rk(_u32(b, 6)))
        elif t == 0x00BD and len(b) >= 6:
            r, c0 = _u16(b, 0), _u16(b, 2)
            k = (len(b) - 6) // 6
            for j in range(k):
                put(r, c0 + j, _rk(_u32(b, 4 + 6 * j + 2)))
        elif t == 0x0204 and len(b) >= 9:
            put(_u16(b, 0), _u16(b, 2), _xl_string(b, 6)[0])
        elif t == 0x0006 and len(b) >= 20:
            r, c = _u16(b, 0), _u16(b, 2)
            if b[12] == 0xFF and b[13] == 0xFF:
                pending = (r, c) if b[6] == 0 else None
            else:
                put(r, c, struct.unpack("<d", b[6:14])[0])
        elif t == 0x0207 and pending and len(b) >= 3:
            put(pending[0], pending[1], _xl_string(b, 0)[0])
            pending = None
        if len(cells) > MAX_CELLS:
            raise ValueError("The spreadsheet is too large to import.")
    return _grid(cells, rmax, cmax)


# ------------------------------------------------------------------ entry point

def read_table(data: bytes, name: str = "") -> dict:
    if data[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        return {"rows": parse_xls(data), "kind": "xls", "dc": False}
    if data[:4] == b"PK\x03\x04":
        return {"rows": parse_xlsx(data), "kind": "xlsx", "dc": False}
    text = decode_text(data)
    if text.lstrip()[:1] == "<" and re.search(r"<table\b", text[:200000], re.I):
        return {"rows": parse_html(text), "kind": "html", "dc": False}
    rows, dc = parse_csv(text)
    return {"rows": rows, "kind": "csv", "dc": dc}


# ------------------------------------------------------------------ column detection

_EXCL = {"ac", "bus", "grid", "limit", "set", "setpoint", "phase", "line", "insulation", "iso", "leakage", "ground", "gfdi",
         "gfi", "neutral", "riso", "battery", "bat", "max", "min", "rated", "nominal", "start", "startup"}
_DCV = {"dc", "pv", "mppt", "mpp", "vdc", "vpv", "upv", "udc", "input", "string", "array"}
_DCI = {"dc", "pv", "mppt", "mpp", "idc", "ipv", "input", "string", "array"}
_ACX = {"dc", "pv", "mppt", "mpp", "input", "string", "array", "reactive", "apparent", "factor", "limit", "set", "setpoint", "kwh",
        "wh", "mwh", "energy", "yield", "available", "potential", "expected", "irradiance", "var", "kvar", "va", "kva", "rated",
        "max", "min", "curtailment", "curtail", "percent", "pct", "derate", "nominal"}


def _tokens(s: str):
    return re.findall(r"[a-z]+|\d+", s.lower())


def _split_dev(h: str):
    h = h.strip()
    k = h.rfind(":")
    if k > 0 and re.search(r"[A-Za-z]", h[:k]) and h[k + 1:].strip():
        return h[:k].strip(), h[k + 1:].strip()
    return "", h


_KEYN = {"voltage", "volt", "volts", "current", "amps", "amp", "mppt", "mpp", "pv", "input", "string", "vdc", "idc", "vpv", "ipv",
         "upv", "udc", "dc", "array", "channel", "ch", "tracker"}


def _first_num(tk):
    """MPPT number: the first number that directly follows a DC keyword ("MPPT 2", "PV1", "DC Voltage 3"), else 1."""
    for j in range(1, len(tk)):
        if tk[j].isdigit() and tk[j - 1] in _KEYN:
            return int(tk[j])
    return 1


def _fahr(s: str) -> bool:
    return bool(re.search(r"°\s*f\b|\bdeg\s*f\b|\(f\)|fahrenheit|\bdegf\b", s.lower()))


def classify(h: str):
    """Header text -> (kind, index) with kind in v, i, ac, poa, ghi, ta, tm, time, or None."""
    _, rest = _split_dev(h)
    tk = _tokens(rest)
    ts = set(tk)
    if not tk:
        return None, 0
    has = lambda pre: any(t.startswith(pre) for t in tk)
    excl = bool(ts & _EXCL)
    if not excl and (has("volt") or ts & {"vdc", "vpv", "upv", "udc"}) and ts & _DCV:
        return "v", _first_num(tk)
    if not excl and (has("curr") or has("amp") or ts & {"idc", "ipv"}) and ts & _DCI:
        return "i", _first_num(tk)
    if has("temp") or ts & {"tamb", "tmod"}:
        if ts & {"inverter", "internal", "heatsink", "igbt", "cabinet", "board", "radiator", "transformer"}:
            return None, 0
        if ts & {"module", "panel", "cell", "bom", "back", "tmod", "pv"}:
            return "tm", 0
        if ts & {"ambient", "air", "tamb", "outdoor", "outside"}:
            return "ta", 0
        return None, 0
    if ts & {"poa", "pyranometer", "tilt", "tilted"} or ("plane" in ts and "array" in ts):
        return "poa", 0
    if ts & {"irradiance", "insolation", "irr", "irradiation", "radiation", "ghi"}:
        return ("ghi" if ts & {"ghi", "global", "horizontal"} else "poa"), 0
    if not ts & _ACX and ("pac" in ts or "power" in ts or "kw" in ts or "mw" in ts or ("ac" in ts and ts & {"w", "p"})):
        return "ac", 0
    if ts & {"time", "date", "timestamp", "datetime"}:
        return "time", 0
    return None, 0


def _ac_scale(h: str, col_vals):
    tk = set(_tokens(_split_dev(h)[1]))
    if "mw" in tk:
        return 1000.0
    if "kw" in tk:
        return 1.0
    if "w" in tk:
        return 0.001
    mx = max((abs(v) for v in col_vals if v is not None), default=0)
    return 0.001 if mx > 3000 else 1.0


def detect(rows) -> dict:
    hdr = -1
    for r in range(min(len(rows), 40)):
        kinds = [classify(c)[0] if isinstance(c, str) else None for c in rows[r]]
        if sum(1 for k in kinds if k in ("v", "i")) >= 1 and sum(1 for c in rows[r] if isinstance(c, str) and c.strip()) >= 2:
            hdr = r
            break
    if hdr < 0:
        raise ValueError("No DC voltage or DC current columns found. The importer looks for headers like "
                         "\"DC Voltage 1\", \"Vdc1\", \"PV1 Voltage\", \"MPPT 2 Current\" or \"Idc3\".")
    head = rows[hdr]
    data = rows[hdr + 1:]
    devs, order = {}, []
    time_col = None
    g = {"poa": None, "ghi": None, "ta": None, "tm": None}
    acs = []
    for c, h in enumerate(head):
        if not isinstance(h, str) or not h.strip():
            continue
        kind, idx = classify(h)
        dev = _split_dev(h)[0]
        if kind in ("v", "i"):
            if dev not in devs:
                devs[dev] = {"name": dev or "Inverter", "v": {}, "i": {}, "ac": None, "ac_scale": 1.0}
                order.append(dev)
            devs[dev][kind].setdefault(idx, c)
        elif kind == "ac":
            acs.append((dev, c, h))
        elif kind == "time" and time_col is None:
            time_col = c
        elif kind in g and g[kind] is None:
            g[kind] = c
    for dev, c, h in acs:
        tgt = dev if dev in devs else (order[0] if len(order) == 1 else None)
        if tgt is not None and devs[tgt]["ac"] is None:
            devs[tgt]["ac"] = c
            devs[tgt]["ac_scale"] = _ac_scale(h, [num(r[c]) if c < len(r) else None for r in data[:500]])
    if time_col is None:
        time_col = 0
    out = []
    for d in order:
        x = devs[d]
        n = max(list(x["v"]) + list(x["i"]))
        out.append({"name": x["name"], "n": n, "v": [x["v"].get(k) for k in range(1, n + 1)],
                    "i": [x["i"].get(k) for k in range(1, n + 1)], "ac": x["ac"], "ac_scale": x["ac_scale"]})
    gc = g["poa"] if g["poa"] is not None else g["ghi"]
    return {"hdr": hdr, "time": time_col, "devices": out, "g": gc, "g_kind": ("poa" if g["poa"] is not None else "ghi") if gc is not None else None,
            "ta": g["ta"], "ta_f": _fahr(head[g["ta"]]) if g["ta"] is not None else False,
            "tm": g["tm"], "tm_f": _fahr(head[g["tm"]]) if g["tm"] is not None else False,
            "headers": [h if isinstance(h, str) else "" for h in head]}


def _cell(row, c):
    return row[c] if c is not None and c < len(row) else None


def _f2c(v):
    return None if v is None else (v - 32) * 5 / 9


def day_key(t: str) -> str:
    return re.split(r"[ T]", t.strip(), maxsplit=1)[0] if t.strip() else ""


def records(rows, det, dev=0, dec_comma=False) -> list:
    d = det["devices"][dev]
    out = []
    for r in rows[det["hdr"] + 1:]:
        v = [num(_cell(r, c), dec_comma) for c in d["v"]]
        i = [num(_cell(r, c), dec_comma) for c in d["i"]]
        if not any(x for x in v + i if x is not None and x != 0):
            continue
        tc = _cell(r, det["time"])
        if isinstance(tc, float):
            t = excel_date(tc) if 0 <= tc < 2958466 else str(tc)
        else:
            t = str(tc).strip() if tc is not None else ""
        ac = num(_cell(r, d["ac"]), dec_comma)
        ta = num(_cell(r, det["ta"]), dec_comma)
        tm = num(_cell(r, det["tm"]), dec_comma)
        p = 0.0
        for a, b in zip(v, i):
            if a is not None and b is not None:
                p += a * b
        out.append({"t": t, "day": day_key(t), "v": v, "i": i, "p_kw": p / 1000,
                    "ac": None if ac is None else ac * d["ac_scale"],
                    "g": num(_cell(r, det["g"]), dec_comma),
                    "ta": _f2c(ta) if det["ta_f"] else ta, "tm": _f2c(tm) if det["tm_f"] else tm})
    return out


def _median(xs):
    s = sorted(xs)
    n = len(s)
    if not n:
        return None
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def _st_i(r):
    return "ok" if r >= 0.9 else "warn" if r >= 0.8 else "fail"


def _st_v(r):
    d = abs(1 - r)
    return "ok" if d <= 0.05 else "warn" if d <= 0.12 else "fail"


def compare(recs, plan) -> dict:
    """Each MPPT against the others in the same reading: current per string vs the best MPPT,
    voltage per module vs the median MPPT. Only daylight rows (best current per string >= 20 % of the file's max)."""
    nm = len(plan)
    mx = 0.0
    per = []
    for rec in recs:
        ips, vpm = [], []
        for k in range(nm):
            n, s = plan[k]
            v = rec["v"][k] if k < len(rec["v"]) else None
            i = rec["i"][k] if k < len(rec["i"]) else None
            ips.append(i / s if (s and i is not None) else None)
            vpm.append(v / n if (n and s and v is not None) else None)
        per.append((ips, vpm))
        for x in ips:
            if x is not None and x > mx:
                mx = x
    rows = []
    agg = [{"ri": [], "rv": [], "wi": 0, "fi": 0, "wv": 0, "fv": 0} for _ in range(nm)]
    for ips, vpm in per:
        vi = [x for x in ips if x is not None]
        vv = [x for x in vpm if x is not None and x > 0]
        best = max(vi) if vi else 0
        lit = len(vi) >= 2 and mx > 0 and best >= 0.2 * mx and best > 0
        med = _median(vv) if len(vv) >= 2 else None
        cells = []
        for k in range(nm):
            ri = ips[k] / best if lit and ips[k] is not None else None
            rv = vpm[k] / med if lit and med and vpm[k] is not None else None
            si = _st_i(ri) if ri is not None else None
            sv = _st_v(rv) if rv is not None else None
            cells.append({"ri": ri, "rv": rv, "si": si, "sv": sv})
            if ri is not None:
                agg[k]["ri"].append(ri)
                agg[k]["wi"] += 1 if si == "warn" else 0
                agg[k]["fi"] += 1 if si == "fail" else 0
            if rv is not None:
                agg[k]["rv"].append(rv)
                agg[k]["wv"] += 1 if sv == "warn" else 0
                agg[k]["fv"] += 1 if sv == "fail" else 0
        rows.append({"lit": lit, "cells": cells})
    summ = []
    for k in range(nm):
        a = agg[k]
        mi, mv = _median(a["ri"]), _median(a["rv"])
        n = len(a["ri"])
        st = None
        if n:
            bad, wrn = a["fi"] + a["fv"], a["wi"] + a["wv"]
            if _st_i(mi) == "fail" or (mv is not None and _st_v(mv) == "fail") or bad > n / 4:
                st = "fail"
            elif _st_i(mi) == "warn" or (mv is not None and _st_v(mv) == "warn") or bad + wrn > n / 4:
                st = "warn"
            else:
                st = "ok"
        summ.append({"idx": k + 1, "n": n, "ri": mi, "rv": mv, "wi": a["wi"], "fi": a["fi"], "wv": a["wv"], "fv": a["fv"], "status": st})
    return {"rows": rows, "summ": summ, "lit": sum(1 for r in rows if r["lit"])}


def rnd(x, d):
    if x is None:
        return None
    f = 10 ** d
    return float(int(abs(x) * f + 0.5)) / f * (-1 if x < 0 else 1)


def apply_rec(rec, n_mppt) -> dict:
    m = []
    for k in range(n_mppt):
        v = rec["v"][k] if k < len(rec["v"]) else None
        i = rec["i"][k] if k < len(rec["i"]) else None
        m.append({"v": rnd(v, 1), "i": rnd(i, 2)})
    return {"mppt": m, "ac": rnd(rec["ac"], 2), "g": rnd(rec["g"], 0), "t_amb": rnd(rec["ta"], 1), "t_mod": rnd(rec["tm"], 1)}


def peak_index(recs) -> int:
    best, k = -1.0, -1
    for j, r in enumerate(recs):
        if r["p_kw"] > best:
            best, k = r["p_kw"], j
    return k


def _pct(x):
    return f"{int(x * 100 + 0.5)} %"


def summ_text(s) -> dict:
    """Plain-language line for one MPPT of compare()["summ"]."""
    title = f"MPPT {s['idx']}"
    if not s["n"]:
        return {"title": title, "body": "Not enough daylight readings to compare with the other MPPTs."}
    parts = [f"Current per string {_pct(s['ri'])} of the best MPPT"]
    if s["rv"] is not None:
        parts.append(f"voltage per module {_pct(s['rv'])} of the middle MPPT")
    li, lv = s["wi"] + s["fi"], s["wv"] + s["fv"]
    if li:
        parts.append(f"current low in {li} of {s['n']} daylight readings")
    if lv:
        parts.append(f"voltage off in {lv}")
    if _st_i(s["ri"]) == "fail" or s["fi"] > s["n"] / 4:
        cause = "Likely a string down on this MPPT (blown fuse, open connector, damaged wire) or heavy shading / soiling."
    elif (s["rv"] is not None and _st_v(s["rv"]) == "fail") or s["fv"] > s["n"] / 4:
        cause = "Voltage differs from the other MPPTs - check modules per string, failed bypass diodes or a ground fault."
    elif s["status"] == "warn":
        cause = "Slightly off - partial shading at some hours or a different orientation. See if it repeats every day."
    else:
        cause = "In line with the other MPPTs."
    return {"title": title, "body": " · ".join(parts) + ". " + cause}
