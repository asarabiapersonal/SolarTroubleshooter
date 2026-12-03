"""Monitoring-file importer: formats, column detection and the MPPT comparison."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

from cps import monimport as M  # noqa: E402

CSV = ('"Site Time","Inv - 3: DC Voltage 1 (Vdc1) (V)","Inv - 3: DC Current 1 (Idc1) (A)","Inv - 3: DC Voltage 2 (Vdc2) (V)",'
       '"Inv - 3: DC Current 2 (Idc2) (A)"\n'
       '11-16-2026 06:00:00,"","","",""\n'
       '11-16-2026 10:00:00,674.5,20.3,686.8,10.1\n'
       '11-16-2026 11:00:00,662.1,23.7,675.4,11.9\n'
       '11-16-2026 12:00:00,656.1,24.4,671.7,12.2\n')


def test_csv_detect_and_peak():
    t = M.read_table(CSV.encode())
    det = M.detect(t["rows"])
    assert det["devices"][0]["name"] == "Inv - 3" and det["devices"][0]["n"] == 2
    recs = M.records(t["rows"], det, 0)
    assert len(recs) == 3 and recs[0]["day"] == "11-16-2026"
    k = M.peak_index(recs)
    assert recs[k]["t"].endswith("12:00:00")
    a = M.apply_rec(recs[k], 2)
    assert a["mppt"][0] == {"v": 656.1, "i": 24.4} and a["g"] is None


def test_compare_flags_half_current_mppt():
    t = M.read_table(CSV.encode())
    recs = M.records(t["rows"], M.detect(t["rows"]), 0)
    same = M.compare(recs, [(18, 4), (18, 4)])        # equal strings: MPPT 2 makes half the current -> string(s) down
    assert same["summ"][1]["status"] == "fail" and same["summ"][0]["status"] == "ok"
    half = M.compare(recs, [(18, 4), (18, 2)])        # MPPT 2 really has half the strings -> fine
    assert half["summ"][1]["status"] == "ok"
    assert "string down" in M.summ_text(same["summ"][1])["body"]


def test_classify():
    assert M.classify("PV2 Voltage(V)") == ("v", 2)
    assert M.classify("Inverter 3: MPPT 3 Current") == ("i", 3)
    assert M.classify("DC Bus Voltage")[0] is None
    assert M.classify("AC Voltage AB")[0] is None
    assert M.classify("Energy (kWh)")[0] is None
    assert M.classify("POA Irradiance (W/m²)")[0] == "poa"
    assert M.classify("Ambient Temp (°F)")[0] == "ta"


def test_all_formats_agree():
    import tempfile
    import check_monimport_js as C
    files = C.build(Path(tempfile.mkdtemp()))
    ref = None
    for name, data in files.items():
        t = M.read_table(data, name)
        recs = M.records(t["rows"], M.detect(t["rows"]), 1, t["dc"])
        sig = [(round(r["p_kw"], 6), r["ac"] and round(r["ac"], 6)) for r in recs]
        ref = ref or sig
        assert sig == ref, name


def test_bad_file():
    try:
        M.detect(M.read_table(b"hello,world\n1,2\n")["rows"])
    except ValueError as e:
        assert "No DC voltage" in str(e)
    else:
        raise AssertionError("expected ValueError")
