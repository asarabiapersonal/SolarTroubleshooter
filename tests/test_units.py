"""Hand-checked °C -> °F conversions of manual text (src/cps/data.py temp_text)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cps.data import localize_temps, temp_text  # noqa: E402


def test_range_keeps_original_and_signs():
    assert temp_text("-30 to +60 °C (derating from +45 °C at PF=1)") == \
        "-22 to +140 °F (-30 to +60 °C) (derating from +113 °F (+45 °C) at PF=1)"


def test_single_values_and_decimals():
    assert temp_text("Module 95 °C · Environment 83 °C") == "Module 203 °F (95 °C) · Environment 181.4 °F (83 °C)"
    assert temp_text("RSD -40 to +85 °C") == "RSD -40 to +185 °F (-40 to +85 °C)"   # -40 is the same in both


def test_tolerance_converts_as_a_difference():
    assert temp_text("T ±2 °C") == "T ±3.6 °F (±2 °C)"      # not ±35.6


def test_coefficients_and_celsius_mode_untouched():
    assert temp_text("βVoc -0.27 %/°C") == "βVoc -0.27 %/°C"
    assert temp_text("RSD -40 to +85 °C", use_f=False) == "RSD -40 to +85 °C"


def test_localize_is_a_deep_copy():
    raw = {"a": ["0 °C", {"b": "100 °C"}], "n": 5}
    out = localize_temps(raw)
    assert out == {"a": ["32 °F (0 °C)", {"b": "212 °F (100 °C)"}], "n": 5}
    assert raw["a"][0] == "0 °C"
