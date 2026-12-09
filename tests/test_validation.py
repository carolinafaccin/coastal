"""The pipeline must reproduce the numbers published in the paper (needs sources_dir; skipped without it)."""
import json

import pytest

from coastal import config, landcover, metrics, population

CFG = config.ROOT / "config" / "config.local.json"
pytestmark = pytest.mark.skipif(not CFG.exists(), reason="config/config.local.json not set")


@pytest.fixture(scope="module")
def data():
    sources_dir = __import__("pathlib").Path(json.loads(CFG.read_text(encoding="utf-8"))["sources_dir"])
    aulinor = config.aulinor_dir(sources_dir)
    lc = landcover.load_landcover(aulinor)
    bnd = landcover.load_boundaries(aulinor)
    pop = population.fetch(sources_dir, sorted(bnd["nm_mun"]))
    return aulinor, lc, pop


def test_published_numbers(data):
    _, lc, pop = data
    val = metrics.validate(metrics.urban_growth(lc), metrics.population_growth(pop))
    assert val["ok"].all(), val[~val["ok"]].to_string()


def test_matches_original_workbook(data):
    aulinor, lc, _ = data
    diff, n = metrics.compare_with_workbook(metrics.urban_by_year(lc),
                                            aulinor / "mapbiomas" / "aulinor_analise_mapbiomas_final.xlsx")
    assert n > 100 and diff < 0.05


def test_new_urban_area_is_mostly_traceable(data):
    _, lc, _ = data
    traced = metrics.land_replaced(lc)["area_km2"].sum()
    new = metrics.urban_growth(lc).set_index("nm_mun").loc["AULINOR (20 municipalities)", "growth_km2"]
    assert 0.9 * new <= traced <= new


def test_national_rasters_reproduce_the_paper():
    """With MapBiomas Collection 9, the Earth Engine sums give the paper's AULINOR numbers (needs the cache)."""
    import pandas as pd
    from coastal import national
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    sources_dir, outputs_dir = (__import__("pathlib").Path(cfg[k]) for k in ("sources_dir", "outputs_dir"))
    start, end = config.NATIONAL_START, config.NATIONAL_END
    cache = outputs_dir / "cache" / f"gee_transitions_c{config.NATIONAL_COLLECTION}_{start}_{end}.csv"
    if not cache.exists():
        pytest.skip("no Earth Engine cache")
    trans = pd.read_csv(cache, dtype={"cd_mun": str}, encoding="utf-8")
    muns = national.municipalities(sources_dir)
    assert muns["coastal"].sum() == 279
    v = national.validate_aulinor(national.aulinor_check(trans, muns, start, end))
    assert v["ok"].all(), v[~v["ok"]].to_string()
