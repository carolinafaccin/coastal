"""MapBiomas classes present in AULINOR, grouped for the analysis and the figures.

Groups and colors follow the brand palette (brand.py, synced from lina-brand). Class
names in English come from the MapBiomas legend.
"""
from . import brand as b

# class_id: (name, group)
CLASSES = {
    3: ("Forest Formation", "Forest"),
    9: ("Forest Plantation", "Forestry"),
    11: ("Wetland", "Wetland and grassland"),
    12: ("Grassland", "Wetland and grassland"),
    15: ("Pasture", "Pasture, crops and mosaic"),
    21: ("Mosaic of Uses", "Pasture, crops and mosaic"),
    23: ("Beach, Dune and Sand Spot", "Beach and dune"),
    24: ("Urban Area", "Urban"),
    25: ("Other non Vegetated Areas", "Other non-vegetated"),
    33: ("River, Lake and Ocean", "Water"),
    39: ("Soybean", "Pasture, crops and mosaic"),
    40: ("Rice", "Pasture, crops and mosaic"),
    41: ("Other Temporary Crops", "Pasture, crops and mosaic"),
    49: ("Wooded Sandbank Vegetation", "Restinga"),
    50: ("Herbaceous Sandbank Vegetation", "Restinga"),
}
URBAN = 24

# Stacking order, bottom to top (urban on top), and brand colors
GROUPS = {
    "Water": b.GREY,
    "Wetland and grassland": b.SAGE_LIGHT,
    "Forest": b.SAGE_DARK,
    "Restinga": b.SAGE,
    "Beach and dune": b.YELLOW,
    "Pasture, crops and mosaic": b.PEACH,
    "Forestry": b.RUST,
    "Other non-vegetated": "#9C9A8C",   # neutral-400 of the site scheme
    "Urban": b.ORANGE,
}

# Ecosystems that protect the coast and are hard to recover once built over
SENSITIVE = ["Wetland and grassland", "Restinga", "Beach and dune"]


# ---- National mode (MapBiomas Collection 9 or 10 rasters, all coastal municipalities) ----
# 1985 land cover of the new urban area, in fixed order (coastal ecosystems first, then the rest).
# Codes from the Collection 9 and 10 legends; restinga, mangrove and salt flat (apicum) are classes
# of their own there. Grassland (12) is not counted as a coastal ecosystem here, unlike the
# paper's "Wetland and grassland" group (see national.aulinor_check).
COASTAL = {
    "Beach, dune and sand": ([23], b.YELLOW),
    "Restinga": ([49, 50], b.SAGE),
    "Mangrove": ([5], b.SAGE_DARK),
    "Salt flat (apicum)": ([32], b.OCRE[1]),
    "Wetland": ([11], b.SAGE_LIGHT),
}
OTHER_COVER = ("Other cover", b.OTHER)
# 0: outside the classified area; 27: not observed by the satellite in that year.
UNOBSERVED = [0, 27]
