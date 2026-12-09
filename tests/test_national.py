"""National mode: summaries from a synthetic transition table (no data or Earth Engine needed)."""
import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import box

from coastal import national


def make():
    """A: 2 km² urban in 1985; by 2023 +3 km² from beach, +1 from mangrove, +4 from pasture, +2 unobserved.
    B: 1 km² urban stays urban, 1 km² of restinga becomes urban, 0.5 km² of urban becomes water."""
    muns = gpd.GeoDataFrame({"cd_mun": ["1", "2"], "nm_mun": ["A", "B"], "sigla_uf": ["SC", "BA"],
                             "nm_regia": ["Sul", "Nordeste"], "coastal": [True, True], "aulinor": [False, False],
                             "area_km2": [100.0, 50.0]}, geometry=[box(0, 0, 1, 1), box(1, 0, 2, 1)], crs=4326)
    trans = pd.DataFrame([("1", 24, 24, 2.0), ("1", 23, 24, 3.0), ("1", 5, 24, 1.0), ("1", 15, 24, 4.0),
                          ("1", 27, 24, 2.0), ("1", 15, 15, 88.0),
                          ("2", 24, 24, 1.0), ("2", 50, 24, 1.0), ("2", 24, 33, 0.5), ("2", 3, 3, 47.5)],
                         columns=["cd_mun", "class_start", "class_end", "km2"])
    return trans, muns


def test_summary_traces_new_urban_area():
    trans, muns = make()
    s = national.summarize(trans, muns, 1985, 2023).set_index("cd_mun")
    a = s.loc["1"]
    assert a["urban_1985_km2"] == pytest.approx(2.0)
    assert a["urban_2023_km2"] == pytest.approx(12.0)
    assert a["new_urban_km2"] == pytest.approx(10.0)
    assert a["beach_dune_km2"] == pytest.approx(3.0)
    assert a["mangrove_km2"] == pytest.approx(1.0)
    assert a["other_km2"] == pytest.approx(4.0)
    assert a["unobserved_km2"] == pytest.approx(2.0)
    assert a["coastal_ecosystems_pct"] == pytest.approx(50.0)  # 4 of the 8 km² traced to a 1985 class
    b = s.loc["2"]
    assert b["urban_lost_km2"] == pytest.approx(0.5)
    assert b["growth_km2"] == pytest.approx(0.5)
    assert b["restinga_km2"] == pytest.approx(1.0)


def test_totals_recompute_shares():
    trans, muns = make()
    s = national.summarize(trans, muns, 1985, 2023)
    t = national.totals(s.assign(all="x"), "all", 1985, 2023).iloc[0]
    assert t["coastal_ecosystems_pct"] == pytest.approx(5 / 9 * 100)
    assert t["growth_pct"] == pytest.approx((14 - 3.5) / 3.5 * 100)


def test_categories():
    assert national.category(23) == "Beach, dune and sand"
    assert national.category(49) == national.category(50) == "Restinga"
    assert national.category(32) == "Salt flat (apicum)"
    assert national.category(12) == "Other cover"
    assert national.category(27) == "Unobserved"


def test_validate_aulinor_flags_drift():
    check = pd.DataFrame([
        ("AULINOR", "urban area 1985 (km²)", 112.0, 112.03, 112.1),
        ("AULINOR", "urban growth (%)", 60.0, 60.37, 38.4),
        ("Osório", "urban area 1985 (km²)", None, 9.69, 10.8),
    ], columns=["area", "measure", "paper", "polygons", "rasters"])
    v = national.validate_aulinor(check)
    assert len(v) == 2  # only rows with a published value
    assert v["ok"].tolist() == [True, False]


def test_operational_areas_are_not_municipalities():
    assert "4300002" in national.OPERATIONAL_AREAS  # Lagoa dos Patos, in the IBGE list of 280 rows
