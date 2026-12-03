/* Monitoring-file import - exact port of src/cps/monimport.py (tools/check_monimport_js.py compares the two).
   Reads CSV / TSV, .xlsx, Excel 97-2003 .xls and HTML-table ".xls" exports; finds per-MPPT DC V / I, AC power,
   irradiance and temperatures; compares MPPTs with each other. */
const MON = (() => {
  const MAX_CELLS = 2000000;
  const ENT = { lt: "<", gt: ">", amp: "&", quot: '"', apos: "'", nbsp: " " };
  const unescape = (s) => s.replace(/&(#[xX][0-9a-fA-F]+|#[0-9]+|[a-zA-Z]+);/g, (m0, e) => {
    if (e[0] === "#") {
      const code = e[1] === "x" || e[1] === "X" ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
      return code > 0 && code < 0x110000 ? String.fromCodePoint(code) : "";
    }
    return Object.prototype.hasOwnProperty.call(ENT, e) ? ENT[e] : m0;
  });
  const NUM = /^-?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$/;
  function num(v, decComma) {
    if (v === null || v === undefined || typeof v === "boolean") return null;
    if (typeof v === "number") return Number.isNaN(v) ? null : v;
    let s = String(v).trim().replace(/ /g, "").replace(/ /g, "");
    if (s === "") return null;
    if (/^-?\d{1,3}(,\d{3})+(\.\d+)?$/.test(s) && !decComma) s = s.replace(/,/g, "");
    else if (/^-?\d*,\d+$/.test(s) && decComma) s = s.replace(",", ".");
    if (!NUM.test(s)) return null;
    return Number(s);
  }
  const p2 = (x) => String(x).padStart(2, "0");
  function excelDate(v) {
    let days = Math.floor(v);
    let secs = Math.trunc((v - days) * 86400 + 0.5);
    if (secs >= 86400) { days += 1; secs -= 86400; }
    const hh = Math.floor(secs / 3600), mm = Math.floor((secs % 3600) / 60), ss = secs % 60;
    const tm = `${p2(hh)}:${p2(mm)}` + (ss ? `:${p2(ss)}` : "");
    if (days === 0) return tm;
    const d = new Date(Date.UTC(1899, 11, 30) + days * 86400000);
    return `${String(d.getUTCFullYear()).padStart(4, "0")}-${p2(d.getUTCMonth() + 1)}-${p2(d.getUTCDate())} ${tm}`;
  }
  function decodeText(b) {
    if (b[0] === 0xef && b[1] === 0xbb && b[2] === 0xbf) return new TextDecoder("utf-8").decode(b.subarray(3));
    if (b[0] === 0xff && b[1] === 0xfe) return new TextDecoder("utf-16le").decode(b.subarray(2));
    if (b[0] === 0xfe && b[1] === 0xff) return new TextDecoder("utf-16be").decode(b.subarray(2));
    try { return new TextDecoder("utf-8", { fatal: true }).decode(b); } catch (e) { return new TextDecoder("windows-1252").decode(b); }
  }
  const latin1 = (b) => { let s = ""; for (let k = 0; k < b.length; k += 8192) s += String.fromCharCode.apply(null, b.subarray(k, k + 8192)); return s; };
  const utf16 = (b) => new TextDecoder("utf-16le").decode(b);

  // ---------------------------------------------------------------- CSV / HTML
  function parseCsv(text) {
    const lines = text.split("\n").slice(0, 20).filter((ln) => ln.trim());
    const first = lines.length ? lines[0] : "";
    let best = -1, delim = ",";
    for (const d of [",", ";", "\t", "|"]) { const c = first.split(d).length - 1; if (c > best) { best = c; delim = d; } }
    const rows = []; let row = [], cell = "", q = false, i = 0; const n = text.length;
    while (i < n) {
      const ch = text[i];
      if (q) {
        if (ch === '"') { if (i + 1 < n && text[i + 1] === '"') { cell += '"'; i++; } else q = false; }
        else cell += ch;
      } else if (ch === '"') q = true;
      else if (ch === delim) { row.push(cell); cell = ""; }
      else if (ch === "\n" || ch === "\r") {
        if (ch === "\r" && i + 1 < n && text[i + 1] === "\n") i++;
        row.push(cell); cell = ""; rows.push(row); row = [];
      } else { cell += ch; }
      i++;
    }
    if (cell || row.length) { row.push(cell); rows.push(row); }
    return [rows, delim === ";"];
  }
  function parseHtml(text) {
    const rows = [];
    for (const tr of text.matchAll(/<tr\b[^>]*>([\s\S]*?)<\/tr>/gi)) {
      const cells = [...tr[1].matchAll(/<t[dh]\b[^>]*>([\s\S]*?)<\/t[dh]>/gi)].map((m) => unescape(m[1].replace(/<[^>]+>/g, "")).trim());
      rows.push(cells);
    }
    return rows;
  }

  // ---------------------------------------------------------------- XLSX
  const u16 = (b, o) => b[o] | (b[o + 1] << 8);
  const u32 = (b, o) => (b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (b[o + 3] << 24)) >>> 0;
  function unzip(data) {
    let eocd = -1;
    for (let p = data.length - 22; p > Math.max(-1, data.length - 22 - 65557); p--) if (u32(data, p) === 0x06054b50) { eocd = p; break; }
    if (eocd < 0) throw new Error("The file looks like an .xlsx but its zip directory is damaged.");
    const count = u16(data, eocd + 10); let off = u32(data, eocd + 16);
    const out = {};
    for (let k = 0; k < count; k++) {
      if (off + 46 > data.length || u32(data, off) !== 0x02014b50) break;
      const method = u16(data, off + 10), csize = u32(data, off + 20);
      const nlen = u16(data, off + 28), elen = u16(data, off + 30), clen = u16(data, off + 32), lho = u32(data, off + 42);
      const name = new TextDecoder("utf-8").decode(data.subarray(off + 46, off + 46 + nlen));
      const start = lho + 30 + u16(data, lho + 26) + u16(data, lho + 28);
      out[name] = [method, data.subarray(start, start + csize)];
      off += 46 + nlen + elen + clen;
    }
    return out;
  }
  async function inflate(entry) {
    const [method, raw] = entry;
    let b;
    if (method === 0) b = raw;
    else if (method === 8) {
      if (typeof DecompressionStream === "undefined") throw new Error("This browser can't open .xlsx files - save the sheet as .csv and import that.");
      const ds = new DecompressionStream("deflate-raw");
      b = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(ds)).arrayBuffer());
    } else throw new Error("Unsupported compression inside the .xlsx file.");
    return new TextDecoder("utf-8").decode(b);
  }
  const attrs = (s) => { const o = {}; for (const m of s.matchAll(/([\w:.-]+)\s*=\s*"([^"]*)"/g)) if (!(m[1] in o)) o[m[1]] = m[2]; return o; };
  function colIndex(ref) {
    let n = 0;
    for (const ch of ref) {
      if (ch >= "A" && ch <= "Z") n = n * 26 + (ch.charCodeAt(0) - 64);
      else if (ch >= "a" && ch <= "z") n = n * 26 + (ch.charCodeAt(0) - 96);
      else break;
    }
    return n - 1;
  }
  const texts = (xml) => [...xml.replace(/<(?:\w+:)?rPh\b[\s\S]*?<\/(?:\w+:)?rPh>/g, "").matchAll(/<(?:\w+:)?t\b[^>]*>([\s\S]*?)<\/(?:\w+:)?t>/g)].map((m) => unescape(m[1])).join("");
  async function parseXlsx(data) {
    const z = unzip(data);
    let sheet = null;
    if (z["xl/workbook.xml"] && z["xl/_rels/workbook.xml.rels"]) {
      const wb = await inflate(z["xl/workbook.xml"]), rels = await inflate(z["xl/_rels/workbook.xml.rels"]);
      let rid = null;
      for (const m of wb.matchAll(/<(?:\w+:)?sheet\b([^>]*)\/?>/g)) {
        const a = attrs(m[1]);
        if ((a.state || "visible") === "visible") { const k = Object.keys(a).find((x) => x.endsWith(":id")); rid = k ? a[k] : null; break; }
      }
      for (const m of rels.matchAll(/<(?:\w+:)?Relationship\b([^>]*)\/?>/g)) {
        const a = attrs(m[1]);
        if (a.Id === rid) { const t = a.Target || ""; sheet = t.startsWith("/") ? t.slice(1) : "xl/" + t; break; }
      }
    }
    if (!(sheet in z)) {
      const ws = Object.keys(z).filter((k) => k.startsWith("xl/worksheets/") && k.endsWith(".xml")).sort();
      if (!ws.length) throw new Error("No worksheet found in the .xlsx file.");
      sheet = ws[0];
    }
    let sst = [];
    if (z["xl/sharedStrings.xml"]) sst = [...(await inflate(z["xl/sharedStrings.xml"])).matchAll(/<(?:\w+:)?si\b[^>]*>([\s\S]*?)<\/(?:\w+:)?si>/g)].map((m) => texts(m[1]));
    const xml = await inflate(z[sheet]);
    const cells = new Map(); let rmax = -1, cmax = -1, rPrev = -1;
    for (const rm of xml.matchAll(/<(?:\w+:)?row\b([^>]*?)(?:\/>|>([\s\S]*?)<\/(?:\w+:)?row>)/g)) {
      const a = attrs(rm[1]);
      const r = /^\d+$/.test(a.r || "") ? parseInt(a.r, 10) - 1 : rPrev + 1;
      rPrev = r; let cPrev = -1;
      for (const cm of (rm[2] || "").matchAll(/<(?:\w+:)?c\b([^>]*?)(?:\/>|>([\s\S]*?)<\/(?:\w+:)?c>)/g)) {
        const ca = attrs(cm[1]), cb = cm[2] || "";
        const c = ca.r ? colIndex(ca.r) : cPrev + 1;
        cPrev = c;
        const t = ca.t || "n";
        const vm = cb.match(/<(?:\w+:)?v\b[^>]*>([\s\S]*?)<\/(?:\w+:)?v>/);
        const v = vm ? unescape(vm[1]) : null;
        let val;
        if (t === "s") val = v !== null && /^\d+$/.test(v.trim()) && parseInt(v, 10) < sst.length ? sst[parseInt(v, 10)] : null;
        else if (t === "inlineStr") val = texts(cb);
        else if (t === "str" || t === "d") val = v;
        else if (t === "b" || t === "e") val = null;
        else val = num(v);
        if (val === null || val === "") continue;
        cells.set(r * 65536 + c, [r, c, val]);
        rmax = Math.max(rmax, r); cmax = Math.max(cmax, c);
        if (cells.size > MAX_CELLS) throw new Error("The spreadsheet is too large to import.");
      }
    }
    return grid(cells, rmax, cmax);
  }
  function grid(cells, rmax, cmax) {
    const rows = [];
    for (let r = 0; r <= rmax; r++) rows.push(new Array(cmax + 1).fill(null));
    for (const [r, c, v] of cells.values()) rows[r][c] = v;
    return rows;
  }

  // ---------------------------------------------------------------- XLS (CFB + BIFF8)
  function cfbStream(data) {
    if (data.length < 512) throw new Error("The .xls file is too short.");
    const ss = 1 << u16(data, 0x1e), ms = 1 << u16(data, 0x20);
    if ((ss !== 512 && ss !== 4096) || ms !== 64) throw new Error("The .xls file header is damaged.");
    const nfat = u32(data, 0x2c), dirStart = u32(data, 0x30), cutoff = u32(data, 0x38);
    const minifatStart = u32(data, 0x3c), difatStart = u32(data, 0x44), ndifat = u32(data, 0x48);
    const nsec = Math.floor((data.length - ss) / ss) + 1, limit = nsec + 8;
    const sector = (s) => { const o = (s + 1) * ss; return data.subarray(o, o + ss); };
    const difat = []; for (let k = 0; k < 109; k++) difat.push(u32(data, 0x4c + 4 * k));
    let s = difatStart, guard = 0;
    while (s < 0xfffffffa && guard < ndifat && guard < limit) {
      const b = sector(s), k = ss / 4 - 1;
      for (let j = 0; j < k; j++) difat.push(u32(b, 4 * j));
      s = u32(b, 4 * k); guard++;
    }
    const fat = [];
    for (const fs of difat.slice(0, nfat)) {
      if (fs >= 0xfffffffa) continue;
      const b = sector(fs);
      for (let j = 0; j < Math.floor(b.length / 4); j++) fat.push(u32(b, 4 * j));
    }
    const chain = (start, table) => { const out = []; let x = start; while (x < 0xfffffffa && x < table.length && out.length <= limit * (ss / 64)) { out.push(x); x = table[x]; } return out; };
    const cat = (parts) => { let n = 0; for (const p of parts) n += p.length; const o = new Uint8Array(n); let k = 0; for (const p of parts) { o.set(p, k); k += p.length; } return o; };
    const read = (start) => cat(chain(start, fat).map(sector));
    const d = read(dirStart);
    const entries = [];
    for (let o = 0; o + 127 < d.length; o += 128) {
      const nl = u16(d, o + 64);
      entries.push([utf16(d.subarray(o, o + Math.max(0, Math.min(nl, 64) - 2))), d[o + 66], u32(d, o + 116), u32(d, o + 120)]);
    }
    if (!entries.length) throw new Error("The .xls file has no directory.");
    const wb = entries.find((e) => e[1] === 2 && ["workbook", "book"].includes(e[0].toLowerCase()));
    if (!wb) throw new Error("No workbook found inside the .xls file.");
    if (wb[0].toLowerCase() === "book") throw new Error("This is an old Excel 5/95 file - open it in Excel and save as .xlsx or .csv.");
    let out;
    if (wb[3] < cutoff) {
      const mini = read(entries[0][2]), mfb = read(minifatStart);
      const minifat = []; for (let j = 0; j < Math.floor(mfb.length / 4); j++) minifat.push(u32(mfb, 4 * j));
      out = cat(chain(wb[2], minifat).map((x) => mini.subarray(x * 64, (x + 1) * 64)));
    } else out = read(wb[2]);
    return out.subarray(0, wb[3]);
  }
  const f64 = (b, o) => new DataView(b.buffer, b.byteOffset + o, 8).getFloat64(0, true);
  function xlString(b, o) {
    const n = u16(b, o); o += 2;
    const fl = b[o]; o += 1;
    if (fl & 1) return [utf16(b.subarray(o, o + 2 * n)), o + 2 * n];
    return [latin1(b.subarray(o, o + n)), o + n];
  }
  function rk(v) {
    let x;
    if (v & 2) { x = v >>> 2; if (x & 0x20000000) x -= 0x40000000; }
    else { const dv = new DataView(new ArrayBuffer(8)); dv.setUint32(0, 0, true); dv.setUint32(4, (v & 0xfffffffc) >>> 0, true); x = dv.getFloat64(0, true); }
    return v & 1 ? x / 100 : x;
  }
  function sstParse(chunks) {
    const out = [];
    if (!chunks.length || chunks[0].length < 8) return out;
    const total = u32(chunks[0], 4);
    let ci = 0, pos = 8;
    const nxt = () => { ci++; pos = 0; return ci < chunks.length; };
    const skip = (k) => { while (k > 0) { if (pos >= chunks[ci].length) { if (!nxt()) return; } const t = Math.min(k, chunks[ci].length - pos); pos += t; k -= t; } };
    while (out.length < total) {
      if (pos + 3 > chunks[ci].length) { if (!nxt()) break; }
      let b = chunks[ci];
      let n = u16(b, pos); const fl = b[pos + 2]; pos += 3;
      let rt = 0, sz = 0;
      if (fl & 8) { rt = u16(b, pos); pos += 2; }
      if (fl & 4) { sz = u32(b, pos); pos += 4; }
      let wide = fl & 1;
      const parts = [];
      while (n > 0) {
        if (pos >= chunks[ci].length) { if (!nxt()) break; wide = chunks[ci][0] & 1; pos = 1; }
        b = chunks[ci];
        const w = wide ? 2 : 1;
        const take = Math.min(n, Math.floor((b.length - pos) / w));
        if (take <= 0) { pos = b.length; continue; }
        const seg = b.subarray(pos, pos + take * w);
        parts.push(wide ? utf16(seg) : latin1(seg));
        pos += take * w; n -= take;
      }
      out.push(parts.join(""));
      skip(4 * rt + sz);
    }
    return out;
  }
  function parseXls(data) {
    const wb = cfbStream(data);
    const recs = []; let p = 0;
    while (p + 4 <= wb.length) { const t = u16(wb, p), ln = u16(wb, p + 2); recs.push([p, t, wb.subarray(p + 4, p + 4 + ln)]); p += 4 + ln; }
    if (!recs.length || recs[0][1] !== 0x0809 || u16(recs[0][2], 0) !== 0x0600) throw new Error("This .xls is not an Excel 97-2003 workbook - open it in Excel and save as .xlsx or .csv.");
    let sst = [], sheetOff = null;
    for (let i = 0; i < recs.length; i++) {
      const [, t, b] = recs[i];
      if (t === 0x0085 && b.length >= 6) { if (b[5] === 0 && sheetOff === null && (b[4] & 3) === 0) sheetOff = u32(b, 0); }
      else if (t === 0x00fc) { const chunks = [b]; while (i + 1 < recs.length && recs[i + 1][1] === 0x003c) { i++; chunks.push(recs[i][2]); } sst = sstParse(chunks); }
      else if (t === 0x000a) break;
    }
    if (sheetOff === null) throw new Error("No worksheet found in the .xls file.");
    const start = recs.findIndex((r) => r[0] === sheetOff);
    if (start < 0) throw new Error("The .xls worksheet could not be found.");
    const cells = new Map(); let rmax = -1, cmax = -1, pending = null;
    const put = (r, c, v) => { if (v === null || v === undefined || v === "") return; cells.set(r * 65536 + c, [r, c, v]); rmax = Math.max(rmax, r); cmax = Math.max(cmax, c); };
    for (const [, t, b] of recs.slice(start + 1)) {
      if (t === 0x000a) break;
      if (t === 0x00fd && b.length >= 10) { const k = u32(b, 6); put(u16(b, 0), u16(b, 2), k < sst.length ? sst[k] : null); }
      else if (t === 0x0203 && b.length >= 14) put(u16(b, 0), u16(b, 2), f64(b, 6));
      else if (t === 0x027e && b.length >= 10) put(u16(b, 0), u16(b, 2), rk(u32(b, 6)));
      else if (t === 0x00bd && b.length >= 6) { const r = u16(b, 0), c0 = u16(b, 2), k = Math.floor((b.length - 6) / 6); for (let j = 0; j < k; j++) put(r, c0 + j, rk(u32(b, 4 + 6 * j + 2))); }
      else if (t === 0x0204 && b.length >= 9) put(u16(b, 0), u16(b, 2), xlString(b, 6)[0]);
      else if (t === 0x0006 && b.length >= 20) { const r = u16(b, 0), c = u16(b, 2); if (b[12] === 0xff && b[13] === 0xff) pending = b[6] === 0 ? [r, c] : null; else put(r, c, f64(b, 6)); }
      else if (t === 0x0207 && pending && b.length >= 3) { put(pending[0], pending[1], xlString(b, 0)[0]); pending = null; }
      if (cells.size > MAX_CELLS) throw new Error("The spreadsheet is too large to import.");
    }
    return grid(cells, rmax, cmax);
  }

  async function readTable(data) {
    const b = data instanceof Uint8Array ? data : new Uint8Array(data);
    const sig = [0xd0, 0xcf, 0x11, 0xe0, 0xa1, 0xb1, 0x1a, 0xe1];
    if (b.length >= 8 && sig.every((x, k) => b[k] === x)) return { rows: parseXls(b), kind: "xls", dc: false };
    if (b[0] === 0x50 && b[1] === 0x4b && b[2] === 0x03 && b[3] === 0x04) return { rows: await parseXlsx(b), kind: "xlsx", dc: false };
    const text = decodeText(b);
    if (text.trimStart().slice(0, 1) === "<" && /<table\b/i.test(text.slice(0, 200000))) return { rows: parseHtml(text), kind: "html", dc: false };
    const [rows, dc] = parseCsv(text);
    return { rows, kind: "csv", dc };
  }

  // ---------------------------------------------------------------- detection
  const S = (a) => new Set(a);
  const EXCL = S(["ac", "bus", "grid", "limit", "set", "setpoint", "phase", "line", "insulation", "iso", "leakage", "ground", "gfdi",
    "gfi", "neutral", "riso", "battery", "bat", "max", "min", "rated", "nominal", "start", "startup"]);
  const DCV = S(["dc", "pv", "mppt", "mpp", "vdc", "vpv", "upv", "udc", "input", "string", "array"]);
  const DCI = S(["dc", "pv", "mppt", "mpp", "idc", "ipv", "input", "string", "array"]);
  const ACX = S(["dc", "pv", "mppt", "mpp", "input", "string", "array", "reactive", "apparent", "factor", "limit", "set", "setpoint", "kwh",
    "wh", "mwh", "energy", "yield", "available", "potential", "expected", "irradiance", "var", "kvar", "va", "kva", "rated",
    "max", "min", "curtailment", "curtail", "percent", "pct", "derate", "nominal"]);
  const KEYN = S(["voltage", "volt", "volts", "current", "amps", "amp", "mppt", "mpp", "pv", "input", "string", "vdc", "idc", "vpv", "ipv",
    "upv", "udc", "dc", "array", "channel", "ch", "tracker"]);
  const tokens = (s) => s.toLowerCase().match(/[a-z]+|\d+/g) || [];
  const any = (ts, arr) => arr.some((x) => ts.has(x));
  const inter = (ts, set) => { for (const x of set) if (ts.has(x)) return true; return false; };
  const isDigit = (t) => /^\d+$/.test(t);
  function splitDev(h) {
    h = h.trim();
    const k = h.lastIndexOf(":");
    if (k > 0 && /[A-Za-z]/.test(h.slice(0, k)) && h.slice(k + 1).trim()) return [h.slice(0, k).trim(), h.slice(k + 1).trim()];
    return ["", h];
  }
  function firstNum(tk) {
    for (let j = 1; j < tk.length; j++) if (isDigit(tk[j]) && KEYN.has(tk[j - 1])) return parseInt(tk[j], 10);
    return 1;
  }
  const fahr = (s) => /°\s*f\b|\bdeg\s*f\b|\(f\)|fahrenheit|\bdegf\b/.test(s.toLowerCase());
  function classify(h) {
    const rest = splitDev(h)[1];
    const tk = tokens(rest), ts = S(tk);
    if (!tk.length) return [null, 0];
    const has = (pre) => tk.some((t) => t.startsWith(pre));
    const excl = inter(ts, EXCL);
    if (!excl && (has("volt") || any(ts, ["vdc", "vpv", "upv", "udc"])) && inter(ts, DCV)) return ["v", firstNum(tk)];
    if (!excl && (has("curr") || has("amp") || any(ts, ["idc", "ipv"])) && inter(ts, DCI)) return ["i", firstNum(tk)];
    if (has("temp") || any(ts, ["tamb", "tmod"])) {
      if (any(ts, ["inverter", "internal", "heatsink", "igbt", "cabinet", "board", "radiator", "transformer"])) return [null, 0];
      if (any(ts, ["module", "panel", "cell", "bom", "back", "tmod", "pv"])) return ["tm", 0];
      if (any(ts, ["ambient", "air", "tamb", "outdoor", "outside"])) return ["ta", 0];
      return [null, 0];
    }
    if (any(ts, ["poa", "pyranometer", "tilt", "tilted"]) || (ts.has("plane") && ts.has("array"))) return ["poa", 0];
    if (any(ts, ["irradiance", "insolation", "irr", "irradiation", "radiation", "ghi"])) return [any(ts, ["ghi", "global", "horizontal"]) ? "ghi" : "poa", 0];
    if (!inter(ts, ACX) && (ts.has("pac") || ts.has("power") || ts.has("kw") || ts.has("mw") || (ts.has("ac") && any(ts, ["w", "p"])))) return ["ac", 0];
    if (any(ts, ["time", "date", "timestamp", "datetime"])) return ["time", 0];
    return [null, 0];
  }
  function acScale(h, vals) {
    const tk = S(tokens(splitDev(h)[1]));
    if (tk.has("mw")) return 1000.0;
    if (tk.has("kw")) return 1.0;
    if (tk.has("w")) return 0.001;
    let mx = 0; for (const v of vals) if (v !== null && Math.abs(v) > mx) mx = Math.abs(v);
    return mx > 3000 ? 0.001 : 1.0;
  }
  const isStr = (c) => typeof c === "string";
  function detect(rows) {
    let hdr = -1;
    for (let r = 0; r < Math.min(rows.length, 40); r++) {
      const kinds = rows[r].map((c) => (isStr(c) ? classify(c)[0] : null));
      if (kinds.filter((k) => k === "v" || k === "i").length >= 1 && rows[r].filter((c) => isStr(c) && c.trim()).length >= 2) { hdr = r; break; }
    }
    if (hdr < 0) throw new Error('No DC voltage or DC current columns found. The importer looks for headers like "DC Voltage 1", "Vdc1", "PV1 Voltage", "MPPT 2 Current" or "Idc3".');
    const head = rows[hdr], data = rows.slice(hdr + 1);
    const devs = {}, order = []; let timeCol = null;
    const g = { poa: null, ghi: null, ta: null, tm: null };
    const acs = [];
    head.forEach((h, c) => {
      if (!isStr(h) || !h.trim()) return;
      const [kind, idx] = classify(h);
      const dev = splitDev(h)[0];
      if (kind === "v" || kind === "i") {
        if (!(dev in devs)) { devs[dev] = { name: dev || "Inverter", v: new Map(), i: new Map(), ac: null, ac_scale: 1.0 }; order.push(dev); }
        if (!devs[dev][kind].has(idx)) devs[dev][kind].set(idx, c);
      } else if (kind === "ac") acs.push([dev, c, h]);
      else if (kind === "time" && timeCol === null) timeCol = c;
      else if (kind in g && g[kind] === null) g[kind] = c;
    });
    for (const [dev, c, h] of acs) {
      const tgt = dev in devs ? dev : order.length === 1 ? order[0] : null;
      if (tgt !== null && devs[tgt].ac === null) { devs[tgt].ac = c; devs[tgt].ac_scale = acScale(h, data.slice(0, 500).map((r) => (c < r.length ? num(r[c]) : null))); }
    }
    if (timeCol === null) timeCol = 0;
    const out = order.map((d) => {
      const x = devs[d];
      const n = Math.max(...x.v.keys(), ...x.i.keys());
      const rng = []; for (let k = 1; k <= n; k++) rng.push(k);
      return { name: x.name, n, v: rng.map((k) => (x.v.has(k) ? x.v.get(k) : null)), i: rng.map((k) => (x.i.has(k) ? x.i.get(k) : null)), ac: x.ac, ac_scale: x.ac_scale };
    });
    const gc = g.poa !== null ? g.poa : g.ghi;
    return { hdr, time: timeCol, devices: out, g: gc, g_kind: gc !== null ? (g.poa !== null ? "poa" : "ghi") : null,
      ta: g.ta, ta_f: g.ta !== null ? fahr(head[g.ta]) : false, tm: g.tm, tm_f: g.tm !== null ? fahr(head[g.tm]) : false,
      headers: head.map((h) => (isStr(h) ? h : "")) };
  }
  const cellAt = (row, c) => (c !== null && c !== undefined && c < row.length ? row[c] : null);
  const f2c = (v) => (v === null ? null : ((v - 32) * 5) / 9);
  const dayKey = (t) => (t.trim() ? t.trim().split(/[ T]/)[0] : "");
  const pyStr = (x) => { // Python str() of a float, for a non-date number in the time column
    if (Number.isInteger(x) && Math.abs(x) < 1e16) return x.toFixed(1);
    return String(x);
  };
  function records(rows, det, dev, decComma) {
    const d = det.devices[dev || 0];
    const out = [];
    for (const r of rows.slice(det.hdr + 1)) {
      const v = d.v.map((c) => num(cellAt(r, c), decComma)), i = d.i.map((c) => num(cellAt(r, c), decComma));
      if (!v.concat(i).some((x) => x !== null && x !== 0)) continue;
      const tc = cellAt(r, det.time);
      let t;
      if (typeof tc === "number") t = tc >= 0 && tc < 2958466 ? excelDate(tc) : pyStr(tc);
      else t = tc !== null && tc !== undefined ? String(tc).trim() : "";
      const ac = num(cellAt(r, d.ac), decComma), ta = num(cellAt(r, det.ta), decComma), tm = num(cellAt(r, det.tm), decComma);
      let p = 0.0;
      for (let k = 0; k < Math.min(v.length, i.length); k++) if (v[k] !== null && i[k] !== null) p += v[k] * i[k];
      out.push({ t, day: dayKey(t), v, i, p_kw: p / 1000, ac: ac === null ? null : ac * d.ac_scale, g: num(cellAt(r, det.g), decComma),
        ta: det.ta_f ? f2c(ta) : ta, tm: det.tm_f ? f2c(tm) : tm });
    }
    return out;
  }
  function median(xs) {
    const s = xs.slice().sort((a, b) => a - b), n = s.length;
    if (!n) return null;
    return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2;
  }
  const stI = (r) => (r >= 0.9 ? "ok" : r >= 0.8 ? "warn" : "fail");
  const stV = (r) => { const d = Math.abs(1 - r); return d <= 0.05 ? "ok" : d <= 0.12 ? "warn" : "fail"; };
  function compare(recs, plan) {
    const nm = plan.length; let mx = 0.0; const per = [];
    for (const rec of recs) {
      const ips = [], vpm = [];
      for (let k = 0; k < nm; k++) {
        const [n, s] = plan[k];
        const v = k < rec.v.length ? rec.v[k] : null, i = k < rec.i.length ? rec.i[k] : null;
        ips.push(s && i !== null ? i / s : null);
        vpm.push(n && s && v !== null ? v / n : null);
      }
      per.push([ips, vpm]);
      for (const x of ips) if (x !== null && x > mx) mx = x;
    }
    const rows = [];
    const agg = []; for (let k = 0; k < nm; k++) agg.push({ ri: [], rv: [], wi: 0, fi: 0, wv: 0, fv: 0 });
    for (const [ips, vpm] of per) {
      const vi = ips.filter((x) => x !== null), vv = vpm.filter((x) => x !== null && x > 0);
      const best = vi.length ? Math.max(...vi) : 0;
      const lit = vi.length >= 2 && mx > 0 && best >= 0.2 * mx && best > 0;
      const med = vv.length >= 2 ? median(vv) : null;
      const cells = [];
      for (let k = 0; k < nm; k++) {
        const ri = lit && ips[k] !== null ? ips[k] / best : null;
        const rv = lit && med && vpm[k] !== null ? vpm[k] / med : null;
        const si = ri !== null ? stI(ri) : null, sv = rv !== null ? stV(rv) : null;
        cells.push({ ri, rv, si, sv });
        if (ri !== null) { agg[k].ri.push(ri); agg[k].wi += si === "warn" ? 1 : 0; agg[k].fi += si === "fail" ? 1 : 0; }
        if (rv !== null) { agg[k].rv.push(rv); agg[k].wv += sv === "warn" ? 1 : 0; agg[k].fv += sv === "fail" ? 1 : 0; }
      }
      rows.push({ lit, cells });
    }
    const summ = [];
    for (let k = 0; k < nm; k++) {
      const a = agg[k], mi = median(a.ri), mv = median(a.rv), n = a.ri.length;
      let st = null;
      if (n) {
        const bad = a.fi + a.fv, wrn = a.wi + a.wv;
        if (stI(mi) === "fail" || (mv !== null && stV(mv) === "fail") || bad > n / 4) st = "fail";
        else if (stI(mi) === "warn" || (mv !== null && stV(mv) === "warn") || bad + wrn > n / 4) st = "warn";
        else st = "ok";
      }
      summ.push({ idx: k + 1, n, ri: mi, rv: mv, wi: a.wi, fi: a.fi, wv: a.wv, fv: a.fv, status: st });
    }
    return { rows, summ, lit: rows.filter((r) => r.lit).length };
  }
  const rnd = (x, d) => { if (x === null || x === undefined) return null; const f = 10 ** d; return (Math.trunc(Math.abs(x) * f + 0.5) / f) * (x < 0 ? -1 : 1); };
  function applyRec(rec, nMppt) {
    const m = [];
    for (let k = 0; k < nMppt; k++) m.push({ v: rnd(k < rec.v.length ? rec.v[k] : null, 1), i: rnd(k < rec.i.length ? rec.i[k] : null, 2) });
    return { mppt: m, ac: rnd(rec.ac, 2), g: rnd(rec.g, 0), t_amb: rnd(rec.ta, 1), t_mod: rnd(rec.tm, 1) };
  }
  function peakIndex(recs) { let best = -1.0, k = -1; recs.forEach((r, j) => { if (r.p_kw > best) { best = r.p_kw; k = j; } }); return k; }
  const pct = (x) => `${Math.trunc(x * 100 + 0.5)} %`;
  function summText(s) {
    const title = `MPPT ${s.idx}`;
    if (!s.n) return { title, body: "Not enough daylight readings to compare with the other MPPTs." };
    const parts = [`Current per string ${pct(s.ri)} of the best MPPT`];
    if (s.rv !== null) parts.push(`voltage per module ${pct(s.rv)} of the middle MPPT`);
    const li = s.wi + s.fi, lv = s.wv + s.fv;
    if (li) parts.push(`current low in ${li} of ${s.n} daylight readings`);
    if (lv) parts.push(`voltage off in ${lv}`);
    let cause;
    if (stI(s.ri) === "fail" || s.fi > s.n / 4) cause = "Likely a string down on this MPPT (blown fuse, open connector, damaged wire) or heavy shading / soiling.";
    else if ((s.rv !== null && stV(s.rv) === "fail") || s.fv > s.n / 4) cause = "Voltage differs from the other MPPTs - check modules per string, failed bypass diodes or a ground fault.";
    else if (s.status === "warn") cause = "Slightly off - partial shading at some hours or a different orientation. See if it repeats every day.";
    else cause = "In line with the other MPPTs.";
    return { title, body: parts.join(" · ") + ". " + cause };
  }
  return { summText, readTable, detect, records, compare, applyRec, peakIndex, classify, num, excelDate, dayKey };
})();
if (typeof module !== "undefined") module.exports = MON;
