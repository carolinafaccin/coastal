"""Case studies: pixel maps of what the new urban land was in the start year, in selected municipalities.

For each municipality, Earth Engine returns a small raster (native 30 m MapBiomas grid, EPSG:4326)
around its urban area, with one code per pixel (see CODES); it is cached as .npz in
outputs_dir/cache/cases/. The selection comes from the national table: municipalities where
coastal ecosystems were a large share, or a large area, of the new urban land in both Collection 9
and Collection 10, plus a contrast between a port town and a second-home town on restinga.
"""
import numpy as np
import pandas as pd

from .classes import COASTAL, URBAN, UNOBSERVED
from .national import ASSETS, SLUG

# Pixel codes of the case rasters
OUTSIDE, LAND, WATER, URBAN_BEFORE = 0, 1, 2, 3
NEW = {name: 10 + i for i, name in enumerate(COASTAL)}  # new urban land by start-year ecosystem
NEW_OTHER, NEW_UNOBSERVED = 15, 16
WATER_CLASSES = [33, 31]  # river, lake and ocean; aquaculture

CASES = [
    {"slug": "bertioga", "codes": ["3506359"], "title": "Bertioga (SP)",
     "why": "Among the largest shares and areas in both collections: restinga behind the beaches of the São Paulo north coast, in the municipality whose urban area grew the most in relative terms among the large cases."},
    {"slug": "sao_joao_da_barra", "codes": ["3305000"], "title": "São João da Barra (RJ)",
     "why": "The largest share of coastal ecosystems among municipalities with at least 5 km² of new urban land in both collections: beach, dune and restinga, around the town and at the Açu port complex."},
    {"slug": "luis_correia", "codes": ["2205706"], "title": "Luís Correia (PI)",
     "why": "Dunes: the second largest share in both collections, on the short coast of Piauí."},
    {"slug": "aquiraz", "codes": ["2301000"], "title": "Aquiraz (CE)",
     "why": "The paper's pattern in the Northeast: beach towns over beach and dune next to a state capital (Fortaleza)."},
    {"slug": "itapoa", "codes": ["4208450"], "title": "Itapoá (SC)",
     "why": "Restinga on the north coast of Santa Catarina, more than half of the new urban land in both collections."},
    {"slug": "matinhos", "codes": ["4115705"], "title": "Matinhos (PR)",
     "why": "Restinga on the Paraná coast, the state with the largest share of coastal ecosystems in the new urban land."},
    {"slug": "guaratuba", "codes": ["4109609"], "title": "Guaratuba (PR)",
     "why": "Restinga on the Paraná coast, next to Matinhos across the Guaratuba bay."},
    {"slug": "macapa", "codes": ["1600303"], "title": "Macapá (AP)",
     "why": "The largest area of wetland that became urban: the ressacas, seasonally flooded lowlands inside the city."},
    {"slug": "port_vs_second_homes", "codes": ["4216206", "3506359"],
     "title": "A port town and a second-home town: São Francisco do Sul (SC) and Bertioga (SP)",
     "why": "The same ecosystem, restinga, under two kinds of growth: around one of the main ports of the South and in beach neighborhoods of second homes. Same scale in both maps."},
]


def all_codes():
    return sorted({cd for c in CASES for cd in c["codes"]})


def fetch(muns, cd_mun, project, collection, cache_dir, start, end, pad_deg=0.02, refresh=False):
    """Pixel codes around the urban area of one municipality: dict with `codes` (2D uint8) and the grid."""
    path = cache_dir / f"case_c{collection}_{start}_{end}_{cd_mun}.npz"
    if path.exists() and not refresh:
        z = np.load(path)
        return {k: z[k] for k in z.files}
    if not project:
        raise SystemExit("set gee_project in config/config.local.json to query Earth Engine for the case studies")
    import ee
    from shapely.geometry import mapping

    ee.Initialize(project=project)
    img = ee.Image(ASSETS[collection])
    proj = img.select(0).projection().getInfo()
    sx, _, x0, _, sy, y0 = proj["transform"]
    geom = muns.set_index("cd_mun").geometry.loc[cd_mun].simplify(0.00005)
    region = ee.Geometry(mapping(geom), None, False)
    a = img.select(f"classification_{start}").unmask(0)
    b = img.select(f"classification_{end}").unmask(0)

    # window: the urban area (1st to 99th percentile of its pixels) plus a margin, inside the municipality
    ll = ee.Image.pixelLonLat().updateMask(b.eq(URBAN))
    pct = ll.reduceRegion(ee.Reducer.percentile([1, 99]), region, crs=proj["crs"], crsTransform=proj["transform"],
                          maxPixels=1e9, tileScale=4).getInfo()
    minx, miny, maxx, maxy = geom.bounds
    w = (max(minx, pct["longitude_p1"] - pad_deg), max(miny, pct["latitude_p1"] - pad_deg),
         min(maxx, pct["longitude_p99"] + pad_deg), min(maxy, pct["latitude_p99"] + pad_deg))
    c0, c1 = int(np.floor((w[0] - x0) / sx)), int(np.ceil((w[2] - x0) / sx))
    r0, r1 = int(np.floor((w[3] - y0) / sy)), int(np.ceil((w[1] - y0) / sy))

    new = b.eq(URBAN).And(a.neq(URBAN))
    code = (ee.Image(LAND)
            .where(b.eq(0).Or(b.remap(WATER_CLASSES, [1] * len(WATER_CLASSES), 0).eq(1)), WATER)
            .where(b.eq(URBAN).And(a.eq(URBAN)), URBAN_BEFORE)
            .where(new, NEW_OTHER)
            .where(new.And(a.remap(UNOBSERVED, [1] * len(UNOBSERVED), 0).eq(1)), NEW_UNOBSERVED))
    for name, (classes, _) in COASTAL.items():
        code = code.where(new.And(a.remap(classes, [1] * len(classes), 0).eq(1)), NEW[name])
    code = code.clip(region).unmask(OUTSIDE).toByte().rename("code")
    grid = {"dimensions": {"width": c1 - c0, "height": r1 - r0},
            "affineTransform": {"scaleX": sx, "shearX": 0, "translateX": x0 + c0 * sx,
                                "shearY": 0, "scaleY": sy, "translateY": y0 + r0 * sy},
            "crsCode": proj["crs"]}
    arr = ee.data.computePixels({"expression": code, "fileFormat": "NUMPY_NDARRAY", "grid": grid})
    out = {"codes": np.asarray(arr["code"], dtype=np.uint8), "x0": np.float64(x0 + c0 * sx),
           "y0": np.float64(y0 + r0 * sy), "sx": np.float64(sx), "sy": np.float64(sy)}
    cache_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **out)
    return out


def _row(r, start, end):
    cells = [f"{r[f'urban_{start}_km2']:.1f}", f"{r[f'urban_{end}_km2']:.1f}", f"{r['new_urban_km2']:.1f}"]
    cells += [f"{r[f'{SLUG[n]}_km2']:.1f}" for n in COASTAL]
    cells += [f"**{r['coastal_ecosystems_km2']:.1f}**", f"**{r['coastal_ecosystems_pct']:.0f}%**"]
    return cells


def write_page(main, paper, path, collection, paper_collection, start=1985, end=2023):
    """docs/cases.md: one section per case, with its map and a short table in both collections."""
    main, paper = main.set_index("cd_mun"), paper.set_index("cd_mun")
    head = ["", f"Urban {start}", f"Urban {end}", "New urban"] + list(COASTAL) + ["Coastal ecosystems", "Share"]
    lines = ["# Case studies", "",
             f"Where the new urban land of {start}–{end} was a coastal ecosystem, pixel by pixel, in municipalities chosen from the national table (see the [README](../README.md)). "
             f"The maps use MapBiomas Collection {collection}; the tables give Collection {collection} and, for comparison, Collection {paper_collection} (the one the paper used). "
             "Areas in km². \"Share\" is the coastal ecosystem area as a share of the new urban area traced to a land-cover class in "
             f"{start}. The maps show the area around each city, not the whole municipality; the numbers are for the whole municipality.", ""]
    for case in CASES:
        lines += [f"## {case['title']}", "", case["why"], "",
                  f"![Map of {case['title']}: urban land in {start} and new urban land by {end}, colored by what it was in {start}](img/cases/{case['slug']}.png)", ""]
        lines += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        for cd in case["codes"]:
            name = main.loc[cd, "nm_mun"]
            for label, t in ((f"{name}, Collection {collection}", main), (f"{name}, Collection {paper_collection}", paper)):
                lines.append("| " + " | ".join([label] + _row(t.loc[cd], start, end)) + " |")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
