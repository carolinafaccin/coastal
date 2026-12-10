"""National mode: urbanization of coastal ecosystems in every Brazilian municipality facing the sea.

For each municipality, the MapBiomas land-cover transitions between two years (km² from each
class in the start year to each class in the end year) are computed in Google Earth Engine from
the MapBiomas annual maps (30 m; Collection 10 by default, Collection 9 for the paper), so nothing
national has to be downloaded. The query result is cached in outputs_dir/cache/ and everything else (tables, the AULINOR check, figures) is
computed locally from it.

Municipalities: the 279 that IBGE lists as facing the sea (municipios_defrontantes_com_o_mar,
2024 municipal mesh; the list also carries the Lagoa dos Patos operational area, which is not a
municipality and is left out), plus the AULINOR municipalities that do not face it, for the comparison
with the paper. Pixel areas come from ee.Image.pixelArea() (true area on the ellipsoid), and
pixels cut by a municipal boundary count in proportion to the part inside it.
"""
from datetime import date

import geopandas as gpd
import pandas as pd

from .classes import COASTAL, OTHER_COVER, UNOBSERVED, URBAN

GRASSLAND = 12

# Public MapBiomas land-cover assets in Earth Engine, one band per year (classification_<year>)
ASSETS = {
    9: "projects/mapbiomas-public/assets/brazil/lulc/collection9/mapbiomas_collection90_integration_v1",
    10: "projects/mapbiomas-public/assets/brazil/lulc/collection10/mapbiomas_brazil_collection10_coverage_v2",
}
MESH = "ibge/malha_municipal/2024/t1"
# Water bodies that the IBGE mesh carries as "operational areas", not municipalities; the list of
# municipalities facing the sea includes the first one
OPERATIONAL_AREAS = {"4300002": "Lagoa dos Patos", "4300001": "Lagoa Mirim"}

# Aglomeração Urbana do Litoral Norte (RS), the paper's study area
AULINOR = ["Arroio do Sal", "Balneário Pinhal", "Capão da Canoa", "Capivari do Sul", "Caraá", "Cidreira",
           "Dom Pedro de Alcântara", "Imbé", "Itati", "Mampituba", "Maquiné", "Morrinhos do Sul", "Osório",
           "Palmares do Sul", "Terra de Areia", "Torres", "Tramandaí", "Três Cachoeiras", "Três Forquilhas",
           "Xangri-lá"]

# Column slug of each 1985 land-cover category of the new urban area, in the fixed order
SLUG = {"Beach, dune and sand": "beach_dune", "Restinga": "restinga", "Mangrove": "mangrove",
        "Salt flat (apicum)": "salt_flat", "Wetland": "wetland", OTHER_COVER[0]: "other"}
assert list(SLUG)[:-1] == list(COASTAL)

# Coast from north to south, for the state chart
STATES_N_TO_S = ["AP", "PA", "MA", "PI", "CE", "RN", "PB", "PE", "AL", "SE", "BA", "ES", "RJ", "SP", "PR", "SC", "RS"]


def municipalities(sources_dir):
    """Coastal municipalities (and the AULINOR ones) with their boundaries, in EPSG:4326."""
    d = sources_dir / MESH
    lst = pd.read_csv(d / "municipios_defrontantes_com_o_mar.csv", sep=";", dtype=str, encoding="utf-8")
    coastal = set(lst.loc[lst.iloc[:, 1].str.lower() == "true", "cd_mun"]) - set(OPERATIONAL_AREAS)
    names = ", ".join(f"'{n}'" for n in AULINOR)
    codes = ", ".join(f"'{c}'" for c in sorted(coastal))
    g = gpd.read_file(d / "municipios.gpkg", columns=["cd_mun", "nm_mun", "sigla_uf", "nm_regia", "area_km2"],
                      where=f"cd_mun IN ({codes}) OR (sigla_uf = 'RS' AND nm_mun IN ({names}))")
    g["cd_mun"] = g["cd_mun"].astype(str)
    g["coastal"] = g["cd_mun"].isin(coastal)
    g["aulinor"] = (g["sigla_uf"] == "RS") & g["nm_mun"].isin(AULINOR)
    missing = coastal - set(g["cd_mun"])
    if missing or g["aulinor"].sum() != len(AULINOR):
        raise ValueError(f"municipalities not found in the mesh: {sorted(missing)}; AULINOR found {g['aulinor'].sum()}")
    return g.to_crs(4326).sort_values("cd_mun").reset_index(drop=True)


def fetch_transitions(muns, project, start, end, cache, collection, batch=10, refresh=False):
    """km² from each class in `start` to each class in `end`, by municipality (long table).

    Queries Earth Engine in batches of `batch` municipalities and appends each batch to
    `cache`, so an interrupted run resumes where it stopped. Classes are the MapBiomas codes;
    0 marks pixels outside the classified area.
    """
    if cache.exists() and not refresh:
        t = pd.read_csv(cache, dtype={"cd_mun": str}, encoding="utf-8")
        todo = muns[~muns["cd_mun"].isin(set(t["cd_mun"]))]
        if todo.empty:
            return t
    else:
        cache.unlink(missing_ok=True)
        todo = muns
    if not project:
        raise SystemExit("set gee_project in config/config.local.json to query Earth Engine "
                         f"({len(todo)} municipalities missing from {cache.name})")
    import ee
    from shapely.geometry import mapping

    ee.Initialize(project=project)
    img = ee.Image(ASSETS[collection])
    proj = img.select(0).projection().getInfo()
    code = (img.select(f"classification_{start}").unmask(0).multiply(100)
            .add(img.select(f"classification_{end}").unmask(0))).toInt16().rename("code")
    stack = ee.Image.pixelArea().divide(1e6).rename("km2").addBands(code)
    reducer = ee.Reducer.sum().group(groupField=1, groupName="code")
    cache.parent.mkdir(parents=True, exist_ok=True)
    print(f"Earth Engine: {len(todo)} municipalities, {start} -> {end}, MapBiomas Collection {collection}")
    for i in range(0, len(todo), batch):
        part = todo.iloc[i:i + batch]
        feats = [ee.Feature(ee.Geometry(mapping(geom.simplify(0.00005)), None, False), {"cd_mun": cd})
                 for cd, geom in zip(part["cd_mun"], part.geometry)]
        for attempt in range(3):
            try:
                res = stack.reduceRegions(collection=ee.FeatureCollection(feats), reducer=reducer,
                                          crs=proj["crs"], crsTransform=proj["transform"], tileScale=4).getInfo()
                break
            except ee.EEException as e:
                if attempt == 2:
                    raise
                print(f"  retrying batch {i // batch + 1}: {str(e)[:120]}")
        rows = [{"cd_mun": f["properties"]["cd_mun"], "class_start": int(grp["code"]) // 100,
                 "class_end": int(grp["code"]) % 100, "km2": grp["sum"]}
                for f in res["features"] for grp in f["properties"].get("groups", [])]
        # a municipality outside the map (Fernando de Noronha) gets an empty row, so it is not queried again
        rows += [{"cd_mun": f["properties"]["cd_mun"], "class_start": 0, "class_end": 0, "km2": 0.0}
                 for f in res["features"] if not f["properties"].get("groups")]
        pd.DataFrame(rows).to_csv(cache, mode="a", header=not cache.exists(), index=False, encoding="utf-8")
        print(f"  {min(i + batch, len(todo))}/{len(todo)}")
    (cache.with_suffix(".txt")).write_text(
        f"MapBiomas Collection {collection}, asset {ASSETS[collection]}\nbands classification_{start} and classification_{end}\n"
        f"queried on {date.today().isoformat()} (coastal pipeline, national.fetch_transitions)\n", encoding="utf-8")
    return pd.read_csv(cache, dtype={"cd_mun": str}, encoding="utf-8")


def category(class_id):
    """1985 land-cover category of a MapBiomas class (coastal ecosystem, other cover or unobserved)."""
    for name, (codes, _) in COASTAL.items():
        if class_id in codes:
            return name
    return "Unobserved" if class_id in UNOBSERVED else OTHER_COVER[0]


def summarize(trans, muns, start, end):
    """One row per municipality: urban area at both dates and the start-year cover of the new urban area."""
    t = trans.copy()
    u0, u1 = t["class_start"] == URBAN, t["class_end"] == URBAN
    out = muns[["cd_mun", "nm_mun", "sigla_uf", "nm_regia", "coastal", "aulinor", "area_km2"]].set_index("cd_mun")
    out = out.rename(columns={"area_km2": "municipality_km2"})
    out["classified_km2"] = t[t["class_end"] != 0].groupby("cd_mun")["km2"].sum()
    out[f"urban_{start}_km2"] = t[u0].groupby("cd_mun")["km2"].sum()
    out[f"urban_{end}_km2"] = t[u1].groupby("cd_mun")["km2"].sum()
    new = t[u1 & ~u0].assign(cat=lambda d: d["class_start"].map(category))
    out["new_urban_km2"] = new.groupby("cd_mun")["km2"].sum()
    out["urban_lost_km2"] = t[u0 & ~u1].groupby("cd_mun")["km2"].sum()
    wide = new.pivot_table(index="cd_mun", columns="cat", values="km2", aggfunc="sum")
    for name, slug in SLUG.items():
        out[f"{slug}_km2"] = wide[name] if name in wide else 0.0
    out["unobserved_km2"] = wide["Unobserved"] if "Unobserved" in wide else 0.0
    # Grassland is part of "other" here but counted as coastal in the paper (see aulinor_check)
    out["of_which_grassland_km2"] = new[new["class_start"] == GRASSLAND].groupby("cd_mun")["km2"].sum()
    out = out.fillna({c: 0.0 for c in out.columns if c.endswith("_km2")})
    out["growth_km2"] = out[f"urban_{end}_km2"] - out[f"urban_{start}_km2"]
    out["growth_pct"] = out["growth_km2"] / out[f"urban_{start}_km2"].where(out[f"urban_{start}_km2"] > 0) * 100
    out["coastal_ecosystems_km2"] = out[[f"{SLUG[n]}_km2" for n in COASTAL]].sum(axis=1)
    traced = out["new_urban_km2"] - out["unobserved_km2"]
    out["coastal_ecosystems_pct"] = out["coastal_ecosystems_km2"] / traced.where(traced > 0) * 100
    return out.reset_index()


def totals(summary, by, start, end):
    """Sums of the km² columns by a grouping column, with the shares recomputed."""
    km2 = [c for c in summary.columns if c.endswith("_km2")]
    g = summary.groupby(by)[km2].sum()
    g.insert(0, "municipalities", summary.groupby(by).size())
    g["growth_pct"] = g["growth_km2"] / g[f"urban_{start}_km2"] * 100
    g["coastal_ecosystems_pct"] = g["coastal_ecosystems_km2"] / (g["new_urban_km2"] - g["unobserved_km2"]) * 100
    return g.reset_index()


# Published values (paper and README of the paper reproduction)
PAPER = {"AULINOR": {"urban_1985": 112, "urban_2023": 180, "growth_pct": 60, "sensitive_pct": 51},
         "Osório": {"growth_pct": 79}, "Tramandaí": {"growth_km2": 4.7, "growth_pct": 26.2, "sensitive_pct": 85},
         "Imbé": {"growth_km2": 2.6, "growth_pct": 17.1, "sensitive_pct": 76}}
# The paper's "beach, dune, restinga or wetland" groups: Wetland and grassland, Restinga, Beach and dune
PAPER_SENSITIVE = [11, GRASSLAND, 49, 50, 23]


# Tolerances of the raster reproduction of the paper (Collection 9): km² and percentage points
TOLERANCE = {"urban_1985": 1.0, "urban_2023": 1.0, "growth_km2": 0.2, "growth_pct": 1.0, "sensitive_pct": 1.0}


def validate_aulinor(check):
    """Rows of `aulinor_check` with a published value, and whether the rasters match it."""
    keys = {f"urban area {y} (km²)": f"urban_{y}" for y in (1985, 2023)}
    keys.update({"urban growth (km²)": "growth_km2", "urban growth (%)": "growth_pct",
                 "new urban area on beach, dune, restinga, wetland or grassland (%)": "sensitive_pct"})
    v = check[check["paper"].notna()].copy()
    v["tolerance"] = v["measure"].map(keys).map(TOLERANCE)
    # the paper rounds: compare with the polygon value when it has more digits
    ref = v["polygons"].where(v["polygons"].notna(), v["paper"])
    v["ok"] = (v["rasters"] - ref).abs() <= v["tolerance"]
    return v[["area", "measure", "paper", "polygons", "rasters", "tolerance", "ok"]]


def aulinor_check(trans, muns, start, end, polygons_dir=None):
    """AULINOR and the three focus municipalities: the paper, the polygon reproduction and the rasters.

    `polygons_dir` is outputs_dir/tables of the paper reproduction (urban_growth_1985_2023.csv and
    land_replaced_shares.csv); its columns are left empty if those tables are missing.
    """
    names = muns.set_index("cd_mun")["nm_mun"]
    t = trans[trans["cd_mun"].isin(muns.loc[muns["aulinor"], "cd_mun"])].assign(nm_mun=lambda d: d["cd_mun"].map(names))
    poly_g = poly_s = None
    if polygons_dir is not None and (polygons_dir / "urban_growth_1985_2023.csv").exists():
        poly_g = pd.read_csv(polygons_dir / "urban_growth_1985_2023.csv", encoding="utf-8")
        poly_g["nm_mun"] = poly_g["nm_mun"].where(~poly_g["nm_mun"].str.startswith("AULINOR"), "AULINOR")
        poly_g = poly_g.set_index("nm_mun")
        poly_s = pd.read_csv(polygons_dir / "land_replaced_shares.csv", encoding="utf-8")
    rows = []
    for area in ["AULINOR", "Osório", "Tramandaí", "Imbé"]:
        d = t if area == "AULINOR" else t[t["nm_mun"] == area]
        u0 = d.loc[d["class_start"] == URBAN, "km2"].sum()
        u1 = d.loc[d["class_end"] == URBAN, "km2"].sum()
        new = d[(d["class_end"] == URBAN) & (d["class_start"] != URBAN) & ~d["class_start"].isin(UNOBSERVED)]
        raster = {"urban_1985": u0, "urban_2023": u1, "growth_km2": u1 - u0, "growth_pct": (u1 - u0) / u0 * 100,
                  "sensitive_pct": new.loc[new["class_start"].isin(PAPER_SENSITIVE), "km2"].sum() / new["km2"].sum() * 100,
                  "coastal_pct": new.loc[new["class_start"].map(category).isin(COASTAL), "km2"].sum() / new["km2"].sum() * 100}
        poly = {}
        if poly_g is not None:
            r = poly_g.loc[area]
            poly = {"urban_1985": r["km2_1985"], "urban_2023": r["km2_2023"], "growth_km2": r["growth_km2"],
                    "growth_pct": r["growth_pct"],
                    "sensitive_pct": poly_s.loc[(poly_s["area"] == area) & poly_s["sensitive"], "pct"].sum()}
        for key, label in [("urban_1985", f"urban area {start} (km²)"), ("urban_2023", f"urban area {end} (km²)"),
                           ("growth_km2", "urban growth (km²)"), ("growth_pct", "urban growth (%)"),
                           ("sensitive_pct", "new urban area on beach, dune, restinga, wetland or grassland (%)"),
                           ("coastal_pct", "new urban area on coastal ecosystems, national definition (%)")]:
            rows.append({"area": area, "measure": label, "paper": PAPER[area].get(key),
                         "polygons": poly.get(key), "rasters": raster[key]})
    out = pd.DataFrame(rows)
    out["rasters_minus_polygons"] = out["rasters"] - out["polygons"]
    return out
