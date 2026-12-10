"""COASTAL pipeline: MapBiomas land cover + IBGE census -> tables, spatial files and figures.

Two analyses, each a step:

- faccin2026: the paper (Faccin, Souza & Dalcin, 2026), from the AULINOR polygons, checked
  against the published numbers;
- national: every Brazilian municipality facing the sea, from the MapBiomas Collection 10 rasters
  (transitions computed in Google Earth Engine and cached); the same with Collection 9, the paper's,
  checks the AULINOR numbers against the paper;
- cases: maps of selected municipalities, pixel by pixel, of what the new urban land was in 1985.

    python pipeline.py                               # everything
    python pipeline.py --only faccin2026             # the paper: tables, validation, figures
    python pipeline.py --only national               # the national mode: tables and figures
    python pipeline.py --only national docs --figures-only   # redraw figures, copy the README ones
    python pipeline.py --refresh-population          # download the IBGE population again
    python pipeline.py --only national --refresh-gee # query Earth Engine again
    python pipeline.py --only national --collection 9    # only one collection
    python pipeline.py --only cases docs             # case-study maps and docs/cases.md

Inputs come from sources_dir and outputs go to outputs_dir, both set in config/config.local.json
(plus gee_project for the national mode).
"""
import argparse
import shutil
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent / "src"))

from coastal import cases, config, figures, landcover, metrics, national, population, style  # noqa: E402

README_FIGURES = ["urban_timeline", "map_urban_expansion", "urban_growth", "land_replaced", "landcover_change", "map_landcover",
                  "national_map", "national_top", "national_states", "national_regions", "national_states_maps"]
# National tables published in docs/data/ (see docs/data/README.md)
README_TABLES = ["coastal_municipalities", "coastal_states"]


def run_tables(sources_dir, outputs_dir, aulinor, refresh):
    t = outputs_dir / "tables"
    lc = landcover.load_landcover(aulinor)
    bnd = landcover.load_boundaries(aulinor)
    print(f"land cover: {len(lc)} polygons, {lc['ano'].nunique()} years, {lc['nm_mun'].nunique()} municipalities")

    metrics.area_by_class(lc).to_csv(t / "landcover_area_by_class.csv", index=False)
    metrics.urban_by_year(lc).round(4).to_csv(t / "urban_area_by_year.csv")
    growth = metrics.urban_growth(lc)
    growth.round(4).to_csv(t / "urban_growth_1985_2023.csv", index=False)
    metrics.qa_coverage(lc, bnd).round(3).to_csv(t / "qa_coverage.csv", index=False)

    replaced = metrics.land_replaced(lc)
    replaced.round(4).to_csv(t / "land_replaced_by_urban.csv", index=False)
    metrics.replaced_shares(replaced).round(3).to_csv(t / "land_replaced_shares.csv", index=False)

    pop = population.fetch(sources_dir, sorted(bnd["nm_mun"]), refresh=refresh)
    pop.to_csv(t / "population_census.csv", index=False)
    pop_growth = metrics.population_growth(pop)
    pop_growth.round(3).to_csv(t / "population_growth.csv", index=False)

    exp = metrics.urban_expansion(lc)
    out = outputs_dir / "spatial" / "aulinor_urban_expansion.gpkg"
    out.unlink(missing_ok=True)
    for layer, geom in exp.items():
        gpd.GeoDataFrame(geometry=geom).to_file(out, layer=layer, driver="GPKG")

    val = metrics.validate(growth, pop_growth)
    max_diff, n = metrics.compare_with_workbook(metrics.urban_by_year(lc),
                                                aulinor / "mapbiomas" / "aulinor_analise_mapbiomas_final.xlsx")
    val.loc[len(val)] = {"check": f"Urban area vs original workbook, {n} municipality-years (max diff km²)",
                         "published": 0.0, "computed": round(float(max_diff), 3), "tolerance": 0.05,
                         "ok": max_diff <= 0.05}
    val.to_csv(t / "validation.csv", index=False)
    for _, r in val.iterrows():
        print(f"  {'ok ' if r['ok'] else 'FAIL'} {r['check']}: published {r['published']}, computed {r['computed']}")
    return val["ok"].all()


def run_figures(outputs_dir, aulinor):
    style.setup()
    f = outputs_dir / "figures"
    t = outputs_dir / "tables"
    lc = landcover.load_landcover(aulinor)
    bnd = landcover.load_boundaries(aulinor)
    growth = metrics.urban_growth(lc)
    replaced = metrics.land_replaced(lc)
    shares = metrics.replaced_shares(replaced)
    km2 = {"AULINOR": replaced["area_km2"].sum()}
    km2.update({m: replaced.loc[replaced["nm_mun"] == m, "area_km2"].sum() for m in config.FOCUS})

    figures.urban_timeline(lc, growth, f / "urban_timeline.png")
    figures.urban_growth(growth, f / "urban_growth.png")
    figures.landcover_change(lc, f / "landcover_change.png")
    figures.land_replaced(shares, km2, f / "land_replaced.png")
    figures.map_landcover(lc, bnd, f / "map_landcover.png")
    figures.map_urban_expansion(lc, bnd, metrics.urban_expansion(lc), f / "map_urban_expansion.png")
    print(f"figures written to {f}")


def national_dir(outputs_dir, collection):
    """Tables of the national mode; the main collection in tables/national/, others in a subfolder."""
    t = outputs_dir / "tables" / "national"
    return t if collection == config.NATIONAL_COLLECTION else t / f"collection{collection}"


def run_national(sources_dir, outputs_dir, collection, refresh_gee=False, figures_only=False):
    start, end = config.NATIONAL_START, config.NATIONAL_END
    t = national_dir(outputs_dir, collection)
    t.mkdir(parents=True, exist_ok=True)
    muns = national.municipalities(sources_dir)
    ok = True
    if not figures_only:
        cache = outputs_dir / "cache" / f"gee_transitions_c{collection}_{start}_{end}.csv"
        trans = national.fetch_transitions(muns, config.gee_project(), start, end, cache, collection,
                                           refresh=refresh_gee)
        summary = national.summarize(trans, muns, start, end)
        summary.round(4).to_csv(t / f"coastal_municipalities_{start}_{end}.csv", index=False, encoding="utf-8")
        coast = summary[summary["coastal"]]
        by_state = national.totals(coast, "sigla_uf", start, end)
        by_state.round(4).to_csv(t / f"coastal_states_{start}_{end}.csv", index=False, encoding="utf-8")
        check = national.aulinor_check(trans, muns, start, end, outputs_dir / "tables")
        check.round(2).to_csv(t / "aulinor_check.csv", index=False, encoding="utf-8")
        tot = national.totals(coast.assign(all="coast"), "all", start, end).iloc[0]
        print(f"national: {len(coast)} coastal municipalities, urban {tot[f'urban_{start}_km2']:.0f} -> "
              f"{tot[f'urban_{end}_km2']:.0f} km² (+{tot['growth_pct']:.0f}%), new urban {tot['new_urban_km2']:.0f} km², "
              f"of which coastal ecosystems {tot['coastal_ecosystems_km2']:.0f} km² ({tot['coastal_ecosystems_pct']:.0f}%)")
        print(check.round(1).to_string(index=False))
        if collection == config.PAPER_COLLECTION:
            val = national.validate_aulinor(check)
            val.round(2).to_csv(t / "aulinor_validation.csv", index=False, encoding="utf-8")
            for _, r in val.iterrows():
                print(f"  {'ok ' if r['ok'] else 'FAIL'} {r['area']}, {r['measure']}: paper {r['paper']:g}, "
                      f"rasters {r['rasters']:.2f}")
            ok = bool(val["ok"].all())
    summary = pd.read_csv(t / f"coastal_municipalities_{start}_{end}.csv", dtype={"cd_mun": str}, encoding="utf-8")
    by_state = pd.read_csv(t / f"coastal_states_{start}_{end}.csv", encoding="utf-8")
    style.setup()
    f = outputs_dir / "figures"
    if collection != config.NATIONAL_COLLECTION:
        f = f / f"collection{collection}"
        f.mkdir(parents=True, exist_ok=True)
    states = gpd.read_file(sources_dir / national.MESH / "uf.gpkg")
    states["geometry"] = states.geometry.simplify(500)
    src = figures.national_source(collection)
    figures.national_map(summary, muns, states, f / "national_map.png", start, end, source=src)
    figures.national_top(summary, f / "national_top.png", start, end, source=src)
    figures.national_states(by_state, f / "national_states.png", start, end, source=src)
    figures.national_regions(summary, muns, states, f / "national_regions.png", start, end, source=src)
    figures.national_states_maps(summary, muns, states, f / "national_states_maps.png", start, end, source=src)
    print(f"national figures written to {f}")
    return ok


def run_cases(sources_dir, outputs_dir, refresh_gee=False):
    collection = config.NATIONAL_COLLECTION
    muns = national.municipalities(sources_dir)
    f = outputs_dir / "figures" / "cases"
    f.mkdir(parents=True, exist_ok=True)
    style.setup()
    src = figures.national_source(collection)
    rasters = {}
    for cd in cases.all_codes():
        rasters[cd] = cases.fetch(muns, cd, config.gee_project(), collection, outputs_dir / "cache" / "cases",
                                  config.NATIONAL_START, config.NATIONAL_END, refresh=refresh_gee)
    summary = pd.read_csv(outputs_dir / "tables" / "national" / f"coastal_municipalities_{config.NATIONAL_START}_"
                          f"{config.NATIONAL_END}.csv", dtype={"cd_mun": str}, encoding="utf-8").set_index("cd_mun")
    for case in cases.CASES:
        figures.case_map([rasters[cd] for cd in case["codes"]], [summary.loc[cd] for cd in case["codes"]],
                         muns, case, f / f"{case['slug']}.png", source=src)
    print(f"case-study maps written to {f}")


def run_docs(outputs_dir):
    docs = Path(__file__).parent / "docs"
    (docs / "img").mkdir(parents=True, exist_ok=True)
    for name in README_FIGURES:
        shutil.copy(outputs_dir / "figures" / f"{name}.png", docs / "img" / f"{name}.png")
    (docs / "data").mkdir(exist_ok=True)
    period = f"{config.NATIONAL_START}_{config.NATIONAL_END}"
    for name in README_TABLES:
        shutil.copy(outputs_dir / "tables" / "national" / f"{name}_{period}.csv", docs / "data" / f"{name}_{period}.csv")
    paper = outputs_dir / "tables" / "national" / f"collection{config.PAPER_COLLECTION}" / f"coastal_municipalities_{period}.csv"
    if paper.exists():
        shutil.copy(paper, docs / "data" / f"coastal_municipalities_{period}_collection{config.PAPER_COLLECTION}.csv")
    print(f"copied {len(README_FIGURES)} figures to docs/img and {len(README_TABLES)} tables to docs/data")
    shots = outputs_dir / "figures" / "cases"
    if shots.exists():
        (docs / "img" / "cases").mkdir(exist_ok=True)
        for case in cases.CASES:
            shutil.copy(shots / f"{case['slug']}.png", docs / "img" / "cases" / f"{case['slug']}.png")
        t = outputs_dir / "tables" / "national"
        main = pd.read_csv(t / f"coastal_municipalities_{period}.csv", dtype={"cd_mun": str}, encoding="utf-8")
        old = pd.read_csv(paper, dtype={"cd_mun": str}, encoding="utf-8")
        cases.write_page(main, old, docs / "cases.md", config.NATIONAL_COLLECTION, config.PAPER_COLLECTION)
        print(f"copied {len(cases.CASES)} case-study maps and wrote docs/cases.md")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--only", nargs="+", choices=["faccin2026", "national", "cases", "docs"])
    p.add_argument("--figures-only", action="store_true", help="redraw the figures without recomputing the tables")
    p.add_argument("--refresh-population", action="store_true")
    p.add_argument("--refresh-gee", action="store_true", help="query Earth Engine again (national mode)")
    p.add_argument("--collection", type=int, choices=sorted(national.ASSETS),
                   help=f"run the national mode with one MapBiomas collection only (default: {config.NATIONAL_COLLECTION}, "
                        f"then {config.PAPER_COLLECTION} to check the paper)")
    args = p.parse_args()
    steps = args.only or ["faccin2026", "national", "cases", "docs"]

    sources_dir, outputs_dir = config.load()
    ok = True
    if "faccin2026" in steps:
        aulinor = config.aulinor_dir(sources_dir)
        if not args.figures_only:
            ok = run_tables(sources_dir, outputs_dir, aulinor, args.refresh_population)
        run_figures(outputs_dir, aulinor)
    if "national" in steps:
        for c in ([args.collection] if args.collection else [config.NATIONAL_COLLECTION, config.PAPER_COLLECTION]):
            ok = run_national(sources_dir, outputs_dir, c, args.refresh_gee, args.figures_only) and ok
    if "cases" in steps:
        run_cases(sources_dir, outputs_dir, args.refresh_gee)
    if "docs" in steps:
        run_docs(outputs_dir)
    if not ok:
        sys.exit("validation failed: computed values differ from the published ones "
                 "(see tables/validation.csv and tables/national/aulinor_validation.csv)")


if __name__ == "__main__":
    main()
