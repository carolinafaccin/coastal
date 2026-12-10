"""Figures in the project's visual identity (brand palette, Source Code Pro)."""
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from . import metrics, style
from .classes import COASTAL, GROUPS, OTHER_COVER
from .config import FOCUS, YEARS

FOCUS_COLORS = {"Osório": style.ORANGE, "Tramandaí": style.RUST, "Imbé": style.SAGE_D}


def _legend(fig, ncol=5, y=0.075, groups=GROUPS):
    handles = [Patch(facecolor=c, edgecolor="none", label=g) for g, c in groups.items()]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, y), ncol=ncol,
               fontsize=8.5, handlelength=1.1, handleheight=1.1, columnspacing=1.6)


def urban_timeline(lc, growth, out):
    """Urban area of the three focus municipalities, 1985-2023."""
    t = metrics.urban_by_year(lc).loc[FOCUS]
    g = growth.set_index("nm_mun")
    ymax = t.values.max() * 1.12
    fig, ax = plt.subplots(figsize=(10, 5.6))
    fig.subplots_adjust(left=0.08, right=0.76, top=0.78, bottom=0.14)
    # end labels, pushed apart so they never overlap
    ends = sorted(FOCUS, key=lambda m: -t.loc[m, 2023])
    ypos, gap = {}, ymax * 0.05
    for m in ends:
        y = t.loc[m, 2023]
        ypos[m] = min(y, ypos[ends[ends.index(m) - 1]] - gap) if ends.index(m) else y
    for m in FOCUS:
        c = FOCUS_COLORS[m]
        ax.plot(YEARS, t.loc[m], color=c, lw=2.6, marker="o", ms=5, mfc="white", mew=2)
        ax.annotate(f"{t.loc[m, 1985]:.1f}", (1985, t.loc[m, 1985]), xytext=(-8, 0), textcoords="offset points",
                    ha="right", va="center", fontsize=8.5, color=c)
        ax.annotate(f"{m}  {t.loc[m, 2023]:.1f} km²  +{g.loc[m, 'growth_pct']:.0f}%", (2023, t.loc[m, 2023]),
                    xytext=(2024.8, ypos[m]), textcoords="data", ha="left", va="center",
                    fontsize=9, color=c, fontweight="semibold", annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", color=c, lw=0.8, shrinkA=0, shrinkB=4))
    ax.set_xlim(1980, 2024)
    ax.set_ylim(0, ymax)
    ax.set_xticks(YEARS)
    ax.set_xticklabels([str(y) for y in YEARS], fontsize=8.5)
    ax.set_ylabel("Urban area (km²)")
    ax.grid(axis="x", visible=False)
    style.header(fig, "Urban area, 1985–2023",
                 "Osório, Tramandaí and Imbé. Growth over 38 years, in km² and as a share of the 1985 area.")
    style.footer(fig)
    style.save(fig, out)


def urban_growth(growth, out, min_km2=1.0):
    """Dumbbell chart: urban area 1985 vs 2023 by municipality."""
    total = growth[growth["nm_mun"].str.startswith("AULINOR")].iloc[0]
    d = growth[~growth["nm_mun"].str.startswith("AULINOR") & (growth["km2_2023"] >= min_km2)]
    d = d.sort_values("km2_2023")
    fig, ax = plt.subplots(figsize=(10, 6.4))
    fig.subplots_adjust(left=0.2, right=0.9, top=0.8, bottom=0.15)
    for i, (_, r) in enumerate(d.iterrows()):
        ax.plot([r["km2_1985"], r["km2_2023"]], [i, i], color=style.GREY, lw=4, solid_capstyle="round", zorder=1)
        ax.scatter(r["km2_1985"], i, s=55, color=style.SAGE_D, zorder=3)
        ax.scatter(r["km2_2023"], i, s=55, color=style.ORANGE, zorder=3)
        label = "new" if r["km2_1985"] < 0.05 else f"+{r['growth_pct']:.0f}%"
        ax.annotate(label, (r["km2_2023"], i), xytext=(10, 0), textcoords="offset points", va="center",
                    fontsize=8.5, color=style.MUTED)
    ax.set_yticks(range(len(d)))
    ax.set_yticklabels(d["nm_mun"], fontsize=9)
    for lab in ax.get_yticklabels():
        if lab.get_text() in FOCUS:
            lab.set_fontweight("semibold")
            lab.set_color(style.INK)
    ax.set_xlim(0, d["km2_2023"].max() * 1.15)
    ax.set_ylim(-0.7, len(d) - 0.3)
    ax.set_xlabel("Urban area (km²)")
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[Line2D([], [], marker="o", ls="", color=style.SAGE_D, label="1985"),
                       Line2D([], [], marker="o", ls="", color=style.ORANGE, label="2023")],
              loc="lower right", fontsize=9)
    style.header(fig, "Where the urban area grew",
                 f"AULINOR (20 municipalities): {total['km2_1985']:.0f} → {total['km2_2023']:.0f} km² "
                 f"(+{total['growth_pct']:.0f}%).\nMunicipalities with at least {min_km2:.0f} km² of urban area in 2023.")
    style.footer(fig)
    style.save(fig, out)


def landcover_change(lc, out):
    """Stacked land cover by group over time, for the three focus municipalities."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 5.6))
    fig.subplots_adjust(left=0.06, right=0.985, top=0.76, bottom=0.25, wspace=0.28)
    for ax, m in zip(axes, FOCUS):
        d = metrics.area_by_group(lc, [m])
        ax.stackplot(d.index, [d[g] for g in d.columns], colors=list(GROUPS.values()),
                     edgecolor="white", linewidth=0.5)
        ax.set_xlim(1985, 2023)
        ax.set_xticks([1985, 2000, 2015, 2023])
        ax.set_title(m, loc="left", fontsize=10.5, fontweight="semibold", color=style.INK, pad=8)
        ax.grid(visible=False)
        ax.set_ylabel("km²" if m == FOCUS[0] else "")
    _legend(fig, ncol=5, y=0.075)
    style.header(fig, "Land cover, 1985–2023",
                 "Area by land-cover group. Urban area (top, orange) grows while beach, dune, restinga and wetland\n"
                 "classes shrink. The y-axis differs between municipalities; unclassified land (0.4–2%) is not shown.")
    style.footer(fig)
    style.save(fig, out)


def land_replaced(shares, replaced_km2, out):
    """What the new urban area replaced: share by 1985 land-cover group."""
    order = ["AULINOR", "Osório", "Tramandaí", "Imbé"]
    groups = [g for g in GROUPS if g != "Urban"]
    fig, ax = plt.subplots(figsize=(11, 4.9))
    fig.subplots_adjust(left=0.13, right=0.9, top=0.74, bottom=0.27)
    for i, name in enumerate(reversed(order)):
        d = shares[shares["area"] == name].set_index("group")["pct"]
        left = 0
        for g in groups:
            w = d.get(g, 0)
            ax.barh(i, w, left=left, color=GROUPS[g], edgecolor="white", height=0.62)
            if w >= 7:
                dark = g in ("Forest", "Forestry", "Restinga")
                ax.text(left + w / 2, i, f"{w:.0f}%", ha="center", va="center", fontsize=8.5,
                        color="white" if dark else style.INK)
            left += w
        ax.text(101.5, i, f"{replaced_km2[name]:.1f} km²", va="center", fontsize=8.5, color=style.MUTED)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(list(reversed(order)), fontsize=9.5)
    ax.get_yticklabels()[-1].set_fontweight("semibold")
    ax.set_xlim(0, 100)
    ax.set_xticks([])
    ax.grid(visible=False)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.text(101.5, len(order) - 0.45, "new urban\narea traced", fontsize=7.5, color=style.MUTED, va="bottom")
    _legend(fig, ncol=4, y=0.06, groups={g: GROUPS[g] for g in groups})
    style.header(fig, "What the new urban land replaced",
                 "Land cover in 1985 of the area that is urban in 2023 but was not in 1985 (share of the area).\n"
                 "Beach, dune, restinga and wetland: about half of AULINOR and most of Imbé and Tramandaí (land unclassified in 1985 excluded).")
    style.footer(fig)
    style.save(fig, out)


def _scalebar(ax, km=10):
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    x, y = x0 + (x1 - x0) * 0.04, y0 + (y1 - y0) * 0.93
    ax.plot([x, x + km * 1000], [y, y], color=style.INK, lw=2, solid_capstyle="butt")
    ax.text(x + km * 500, y + (y1 - y0) * 0.015, f"{km} km", ha="center", va="bottom", fontsize=8, color=style.INK)


def _label_municipalities(ax, bnd):
    halo = [pe.withStroke(linewidth=2.5, foreground="white")]
    for _, r in bnd.iterrows():
        p = r.geometry.representative_point()
        ax.text(p.x, p.y, r["nm_mun"], ha="center", va="center", fontsize=8.5, fontweight="semibold",
                color=style.INK, path_effects=halo)


def map_landcover(lc, bnd, out):
    """Land cover of the three focus municipalities in 1985 and 2023."""
    b = bnd[bnd["nm_mun"].isin(FOCUS)]
    minx, miny, maxx, maxy = b.total_bounds
    pad = 1500
    fig, axes = plt.subplots(1, 2, figsize=(11, 8.2))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.85, bottom=0.12, wspace=0.03)
    for ax, year in zip(axes, (1985, 2023)):
        d = lc[(lc["ano"] == year) & lc["nm_mun"].isin(FOCUS)]
        for g, color in GROUPS.items():
            sub = d[d["group"] == g]
            if len(sub):
                sub.plot(ax=ax, color=color, linewidth=0)
        b.boundary.plot(ax=ax, color=style.INK, linewidth=0.7)
        ax.set_xlim(minx - pad, maxx + pad)
        ax.set_ylim(miny - pad, maxy + pad)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(str(year), loc="left", fontsize=11, fontweight="semibold", color=style.INK)
        _scalebar(ax)
    _label_municipalities(axes[1], b)
    _legend(fig, ncol=5, y=0.05)
    style.header(fig, "Land cover in 1985 and 2023", "Osório, Tramandaí and Imbé.")
    style.footer(fig)
    style.save(fig, out)


def map_urban_expansion(lc, bnd, expansion, out):
    """Urban area in 1985 and new urban area by 2023."""
    b = bnd[bnd["nm_mun"].isin(FOCUS)]
    minx, miny, maxx, maxy = b.total_bounds
    pad = 1500
    water = lc[(lc["ano"] == 2023) & (lc["group"] == "Water") & lc["nm_mun"].isin(FOCUS)]
    fig, ax = plt.subplots(figsize=(7.4, 8.6))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.86, bottom=0.12)
    area = b.union_all()
    b.plot(ax=ax, color=style.LAND, linewidth=0)
    water.plot(ax=ax, color=style.SAGE_L, linewidth=0)
    expansion["urban_1985"].intersection(area).plot(ax=ax, color=style.RUST, linewidth=0)
    expansion["urban_new"].intersection(area).plot(ax=ax, color=style.ORANGE, linewidth=0)
    b.boundary.plot(ax=ax, color=style.INK, linewidth=0.7)
    ax.set_xlim(minx - pad, maxx + pad)
    ax.set_ylim(miny - pad, maxy + pad)
    ax.set_aspect("equal")
    ax.axis("off")
    _scalebar(ax)
    _label_municipalities(ax, b)
    fig.legend(handles=[Patch(facecolor=style.RUST, label="Urban in 1985"),
                        Patch(facecolor=style.ORANGE, label="New urban area, 1985–2023"),
                        Patch(facecolor=style.SAGE_L, label="Water (2023)")],
               loc="lower center", bbox_to_anchor=(0.5, 0.055), ncol=3, fontsize=8.5, handlelength=1.1)
    style.header(fig, "Urban expansion, 1985–2023", "Osório, Tramandaí and Imbé.")
    style.footer(fig)
    style.save(fig, out)


# ---- National mode -------------------------------------------------------------------------

def national_source(collection):
    return f"Source: MapBiomas Collection {collection}, IBGE municipal mesh 2024; own calculations."


NATIONAL_SOURCE = national_source(9)
# 1985 cover of the new urban area, fixed order: coastal ecosystems, then the rest
COVER = {name: color for name, (_, color) in COASTAL.items()}
COVER[OTHER_COVER[0]] = OTHER_COVER[1]


def _cover_cols():
    from .national import SLUG
    return {name: f"{SLUG[name]}_km2" for name in COVER}


def _cover_legend(fig, y, ncol=6, coastal_only=False):
    names = list(COASTAL) if coastal_only else list(COVER)
    handles = [Patch(facecolor=COVER[n], edgecolor="none", label=n) for n in names]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, y), ncol=ncol, fontsize=8.5,
               handlelength=1.1, handleheight=1.1, columnspacing=1.4)


def national_top(summary, out, start=1985, end=2023, n=20, source=NATIONAL_SOURCE):
    """Municipalities with the most coastal ecosystem turned into urban land, km² by ecosystem."""
    d = summary[summary["coastal"]].nlargest(n, "coastal_ecosystems_km2").iloc[::-1]
    cols = {k: v for k, v in _cover_cols().items() if k in COASTAL}
    fig, ax = plt.subplots(figsize=(10, 7))
    fig.subplots_adjust(left=0.25, right=0.97, top=0.8, bottom=0.185)
    y = range(len(d))
    left = 0
    for name, col in cols.items():
        ax.barh(y, d[col], left=left, color=COVER[name], edgecolor="white", linewidth=0.6, height=0.7)
        left = left + d[col].values
    xmax = left.max()
    for i, (_, r) in enumerate(d.iterrows()):
        ax.text(left[i] + xmax * 0.012, i, f"{r['coastal_ecosystems_pct']:.0f}% of {r['new_urban_km2']:.0f} km²",
                va="center", fontsize=8, color=style.MUTED)
    ax.set_yticks(list(y))
    ax.set_yticklabels([f"{r.nm_mun} ({r.sigla_uf})" for r in d.itertuples()], fontsize=8.5)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, xmax * 1.24)
    ax.set_ylim(-0.6, len(d) - 0.4)
    ax.set_xlabel(f"Coastal ecosystem that became urban, {start}–{end} (km²)")
    ax.grid(axis="y", visible=False)
    _cover_legend(fig, y=0.045, ncol=5, coastal_only=True)
    style.header(fig, "Where cities grew over coastal ecosystems",
                 f"The {n} municipalities facing the sea that built the most over beach, dune, restinga, mangrove,\n"
                 f"salt flat or wetland, {start}–{end}. Right: share of all their new urban area.")
    style.footer(fig, source)
    style.save(fig, out)


SHARE_BINS = [0, 10, 25, 50, 75, 101]
SHARE_LABELS = ["< 10%", "10–25%", "25–50%", "50–75%", "≥ 75%"]


def _spread(ys, gap):
    """Move label positions (sorted top to bottom) apart so that they are at least `gap` apart."""
    out = list(ys)
    for i in range(1, len(out)):
        out[i] = min(out[i], out[i - 1] - gap)
    return out


def national_map(summary, muns, states, out, start=1985, end=2023, n_labels=10, source=NATIONAL_SOURCE):
    """Coastal municipalities as points: size = km² of coastal ecosystem built over, color = its share."""
    crs = 5880
    d = summary[summary["coastal"] & (summary["new_urban_km2"] > 0)].copy()
    pts = muns.set_index("cd_mun").geometry.to_crs(crs).representative_point()
    d["x"], d["y"] = d["cd_mun"].map(pts.x), d["cd_mun"].map(pts.y)
    d["bin"] = pd.cut(d["coastal_ecosystems_pct"].fillna(0), SHARE_BINS, right=False, labels=False)
    smax = d["coastal_ecosystems_km2"].max()
    size = lambda km2: 6 + 420 * km2 / smax  # noqa: E731  marker area proportional to km²
    st = states.to_crs(crs)
    fig, ax = plt.subplots(figsize=(8, 9.4))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.845, bottom=0.05)
    st.plot(ax=ax, color=style.LAND, edgecolor="white", linewidth=0.8)
    d = d.sort_values("coastal_ecosystems_km2", ascending=False)
    ax.scatter(d["x"], d["y"], s=size(d["coastal_ecosystems_km2"]), c=[style.SEQ[int(b)] for b in d["bin"]],
               edgecolor="white", linewidth=0.5, zorder=3)
    # labels in a column over the ocean, east of the coast, with leader lines
    x0, x1 = d["x"].min() - 900_000, d["x"].max() + 1_350_000
    y0, y1 = d["y"].min() - 150_000, d["y"].max() + 150_000
    lab = d.head(n_labels).sort_values("y", ascending=False)
    col = d["x"].max() + 120_000
    ys = _spread(lab["y"].tolist(), (y1 - y0) * 0.032)
    for r, yl in zip(lab.itertuples(), ys):
        ax.plot([r.x, col - 20_000], [r.y, yl], color=style.MUTED, lw=0.5, zorder=2)
        ax.text(col, yl, f"{r.nm_mun} ({r.sigla_uf}) {r.coastal_ecosystems_km2:.1f} km²", va="center",
                fontsize=8, color=style.INK)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.axis("off")
    color_h = [Line2D([], [], marker="o", ls="", ms=8, mfc=c, mec="white", label=l)
               for c, l in zip(style.SEQ, SHARE_LABELS)]
    size_h = [Line2D([], [], marker="o", ls="", ms=size(k) ** 0.5, mfc="none", mec=style.MUTED, label=f"{k:g} km²")
              for k in (1, 5, 15) if k <= smax]
    leg = ax.legend(handles=color_h, title="Share of the new urban\narea that was coastal", loc="lower left",
                    bbox_to_anchor=(0.0, 0.16), fontsize=8, title_fontsize=8, alignment="left", labelspacing=0.6)
    ax.add_artist(leg)
    ax.legend(handles=size_h, title="Coastal ecosystem\nbuilt over", loc="lower left", bbox_to_anchor=(0.0, 0.0),
              fontsize=8, title_fontsize=8, alignment="left", labelspacing=1.2, borderpad=0.6)
    n = int(summary["coastal"].sum())
    style.header(fig, "Cities over coastal ecosystems",
                 f"{n} municipalities facing the sea, {start}–{end}: beach, dune, restinga, mangrove,\n"
                 "salt flat and wetland that became urban land. Ten largest labeled.")
    style.footer(fig, source)
    style.save(fig, out)


def national_states(by_state, out, start=1985, end=2023, source=NATIONAL_SOURCE):
    """Share of the new urban area that was a coastal ecosystem in the start year, by coastal state."""
    from .national import STATES_N_TO_S
    cols = {k: v for k, v in _cover_cols().items() if k in COASTAL}
    d = by_state.set_index("sigla_uf").reindex(STATES_N_TO_S)
    total = by_state.drop(columns="sigla_uf").sum(numeric_only=True)
    rows = [("Coast", total)] + [(uf, d.loc[uf]) for uf in STATES_N_TO_S]
    fig, ax = plt.subplots(figsize=(10, 7))
    fig.subplots_adjust(left=0.08, right=0.97, top=0.8, bottom=0.185)
    ys, right = [], []
    for i, (name, r) in enumerate(rows):
        y = len(rows) - 1 - i - (0.4 if i else 0)
        traced = r["new_urban_km2"] - r["unobserved_km2"]
        left = 0
        for cname, col in cols.items():
            w = r[col] / traced * 100
            ax.barh(y, w, left=left, color=COVER[cname], edgecolor="white", linewidth=0.6, height=0.72)
            left += w
        ys.append(y)
        right.append(left)
        ax.text(left + 0.6, y, f"{left:.0f}% of {r['new_urban_km2']:,.0f} km²", va="center", fontsize=8,
                color=style.INK if i == 0 else style.MUTED, fontweight="semibold" if i == 0 else "normal")
    ax.set_yticks(ys)
    ax.set_yticklabels([n for n, _ in rows], fontsize=9)
    ax.get_yticklabels()[0].set_fontweight("semibold")
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, max(right) * 1.2)
    ax.set_xticks([t for t in range(0, 101, 20) if t <= max(right) * 1.2])
    ax.set_ylim(min(ys) - 0.6, max(ys) + 0.6)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.set_xlabel(f"Share of the new urban area, {start}–{end}, that was a coastal ecosystem in {start}")
    ax.grid(axis="y", visible=False)
    _cover_legend(fig, y=0.045, ncol=5, coastal_only=True)
    style.header(fig, "How much of the new coastal urban land was ecosystem",
                 f"Municipalities facing the sea, by state from north to south. The rest of the new urban area was\n"
                 f"farmland, pasture, forest or other cover in {start} (land not observed by the satellite excluded).")
    style.footer(fig, source)
    style.save(fig, out)


# Stretches of the coast for the regional zooms, north to south
REGIONS = {"North: Amapá to Maranhão": ["AP", "PA", "MA"],
           "Northeast: Piauí to Rio Grande do Norte": ["PI", "CE", "RN"],
           "Northeast: Paraíba to Bahia": ["PB", "PE", "AL", "SE", "BA"],
           "Southeast: Espírito Santo to São Paulo": ["ES", "RJ", "SP"],
           "South: Paraná to Rio Grande do Sul": ["PR", "SC", "RS"]}
MIN_NEW_KM2 = 0.5  # below this much new urban land, the share is not shown
CRS_BR = 5880


def _coastal_polygons(summary, muns):
    """Coastal municipalities with their summary row, in a metric CRS, simplified for small maps."""
    g = muns[muns["coastal"]][["cd_mun", "geometry"]].to_crs(CRS_BR)
    g["geometry"] = g.geometry.simplify(300)
    return g.merge(summary.drop(columns=["nm_regia"], errors="ignore"), on="cd_mun")


def _frame(ax, geoms, near, pad=0.06, aspect=None, right=0.0):
    """Zoom to `geoms`, leaving out parts far from `near` (Trindade in Vitória, Fernando de Noronha).

    `right` widens the box to the east by that fraction, for labels."""
    if near.geom_type == "MultiPolygon":  # the mainland part of the state
        near = max(near.geoms, key=lambda g: g.area)
    minx, miny, maxx, maxy = geoms.geometry.intersection(near.buffer(50_000)).total_bounds
    maxx += (maxx - minx) * right
    w, h = maxx - minx, maxy - miny
    if aspect:  # widen the box to the panel's aspect ratio (height / width)
        if h / w < aspect:
            c = (miny + maxy) / 2
            miny, maxy, h = c - w * aspect / 2, c + w * aspect / 2, w * aspect
        else:
            c = (minx + maxx) / 2
            minx, maxx, w = c - h / aspect / 2, c + h / aspect / 2, h / aspect
    ax.set_xlim(minx - w * pad, maxx + w * pad)
    ax.set_ylim(miny - h * pad, maxy + h * pad)
    ax.set_aspect("equal")
    ax.axis("off")
    return maxx + w * pad


def national_regions(summary, muns, states, out, start=1985, end=2023, n_labels=3, source=NATIONAL_SOURCE):
    """Regional zooms: share of each municipality's new urban area that was a coastal ecosystem."""
    g = _coastal_polygons(summary, muns)
    g["bin"] = pd.cut(g["coastal_ecosystems_pct"].fillna(0), SHARE_BINS, right=False, labels=False)
    small = g["new_urban_km2"] < MIN_NEW_KM2
    st = states.to_crs(CRS_BR)
    fig, axes = plt.subplots(2, 3, figsize=(12, 10.6))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.8, bottom=0.05, wspace=0.04, hspace=0.12)
    halo = [pe.withStroke(linewidth=2.2, foreground="white")]
    for ax, (title, ufs) in zip(axes.flat, REGIONS.items()):
        d = g[g["sigla_uf"].isin(ufs)]
        x_end = _frame(ax, d, st[st["sigla_uf"].isin(ufs)].union_all(), pad=0.05, aspect=1.0, right=0.6)
        y0, y1 = ax.get_ylim()
        x0 = ax.get_xlim()[0]
        st.plot(ax=ax, color=style.LAND, edgecolor="white", linewidth=0.8)
        if small.loc[d.index].any():
            d[small.loc[d.index]].plot(ax=ax, color=style.GREY, edgecolor="white", linewidth=0.2)
        big = d[~small.loc[d.index]]
        big.plot(ax=ax, color=[style.SEQ[int(b)] for b in big["bin"]], edgecolor="white", linewidth=0.2)
        # labels in a column on the east side, with leader lines
        lab = d.nlargest(n_labels, "coastal_ecosystems_km2")
        pts = lab.geometry.representative_point()
        lab = lab.assign(px=pts.x, py=pts.y).sort_values("py", ascending=False)
        col = x_end - (x_end - x0) * 0.36
        ys = _spread(lab["py"].tolist(), (y1 - y0) * 0.09)
        shift = max(0, y0 + (y1 - y0) * 0.05 - ys[-1])
        for r, yl in zip(lab.itertuples(), ys):
            yl += shift
            ax.plot([r.px, col - (x_end - x0) * 0.01], [r.py, yl], color=style.MUTED, lw=0.5)
            ax.text(col, yl, f"{r.nm_mun} ({r.sigla_uf})\n{r.coastal_ecosystems_km2:.1f} km², "
                    f"{r.coastal_ecosystems_pct:.0f}% of {r.new_urban_km2:.0f}", fontsize=7.5, color=style.INK,
                    va="center", path_effects=halo)
        ax.set_title(title, loc="left", fontsize=9.5, fontweight="semibold", color=style.INK)
    leg_ax = axes.flat[-1]
    leg_ax.axis("off")
    handles = [Patch(facecolor=c, edgecolor="none", label=l) for c, l in zip(style.SEQ, SHARE_LABELS)]
    handles.append(Patch(facecolor=style.GREY, edgecolor="none", label=f"less than {MIN_NEW_KM2:g} km² of new urban land"))
    leg_ax.legend(handles=handles, loc="center left", title=f"Share of the new urban area,\n{start}–{end}, that was a\n"
                  f"coastal ecosystem in {start}", fontsize=8.5, title_fontsize=8.5, alignment="left",
                  handlelength=1.1, handleheight=1.1, frameon=False)
    style.header(fig, "Where the new urban land was a coastal ecosystem",
                 f"Municipalities facing the sea, {start}–{end}: share of the new urban area that was beach, dune,\n"
                 f"restinga, mangrove, salt flat or wetland. Labeled: the {n_labels} with the most km² of it in each\n"
                 "stretch, with that area and its share of their new urban area (km²).")
    style.footer(fig, source)
    style.save(fig, out)


def national_states_maps(summary, muns, states, out, start=1985, end=2023, min_km2=0.1, source=NATIONAL_SOURCE):
    """Small multiples by state: the coastal ecosystem that made up most of each municipality's new urban land."""
    from .national import SLUG, STATES_N_TO_S
    g = _coastal_polygons(summary, muns)
    eco = [f"{SLUG[n]}_km2" for n in COASTAL]
    g["main"] = g[eco].idxmax(axis=1).map({f"{SLUG[n]}_km2": n for n in COASTAL})
    g.loc[g["coastal_ecosystems_km2"] < min_km2, "main"] = None
    st = states.to_crs(CRS_BR).set_index("sigla_uf")
    by_uf = g.groupby("sigla_uf")[["coastal_ecosystems_km2", "new_urban_km2", "unobserved_km2"]].sum()
    fig, axes = plt.subplots(3, 6, figsize=(12.5, 9.2))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.77, bottom=0.11, wspace=0.05, hspace=0.25)
    for ax, uf in zip(axes.flat, STATES_N_TO_S):
        d = g[g["sigla_uf"] == uf]
        _frame(ax, d, st.loc[uf].geometry, pad=0.08, aspect=1.25)
        st.loc[[uf]].plot(ax=ax, color=style.LAND, edgecolor="none")
        none = d[d["main"].isna()]
        if len(none):
            none.plot(ax=ax, color=style.GREY, edgecolor="white", linewidth=0.2)
        some = d[d["main"].notna()]
        if len(some):
            some.plot(ax=ax, color=[COVER[m] for m in some["main"]], edgecolor="white", linewidth=0.2)
        r = by_uf.loc[uf]
        pct = r["coastal_ecosystems_km2"] / (r["new_urban_km2"] - r["unobserved_km2"]) * 100
        ax.set_title(f"{uf}  {r['coastal_ecosystems_km2']:.0f} km² · {pct:.0f}%", loc="left", fontsize=8.5,
                     fontweight="semibold", color=style.INK)
    for ax in axes.flat[len(STATES_N_TO_S):]:
        ax.axis("off")
    handles = [Patch(facecolor=COVER[n], edgecolor="none", label=n) for n in COASTAL]
    handles.append(Patch(facecolor=style.GREY, edgecolor="none", label=f"less than {min_km2:g} km²"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.045), ncol=6, fontsize=8.5,
               handlelength=1.1, handleheight=1.1, columnspacing=1.4)
    style.header(fig, "Which coastal ecosystem the cities grew over",
                 f"Municipalities facing the sea by state, north to south, colored by the ecosystem that made up most of the\n"
                 f"coastal ecosystem built over in {start}–{end}. Title: km² of coastal ecosystem that became urban and its share\n"
                 f"of the state's new urban area. Each state at its own scale.")
    style.footer(fig, source)
    style.save(fig, out)


# ---- Case studies ----------------------------------------------------------------------------

def _case_palette():
    from matplotlib.colors import ListedColormap
    from . import cases
    colors = {cases.OUTSIDE: "white", cases.LAND: style.LAND, cases.WATER: style.GREY, cases.URBAN_BEFORE: style.RUST,
              cases.NEW_OTHER: style.PEACH, cases.NEW_UNOBSERVED: style.PEACH}
    colors.update({code: COVER[name] for name, code in cases.NEW.items()})
    return ListedColormap([colors.get(i, "white") for i in range(max(colors) + 1)]), max(colors)


def _case_axes(ax, r, muns, cd, half_w=None, half_h=None):
    """Draw one case raster; returns its half width and height in degrees (for a common scale)."""
    import numpy as np
    cmap, vmax = _case_palette()
    codes = r["codes"]
    h, w = codes.shape
    x0, y0, sx, sy = float(r["x0"]), float(r["y0"]), float(r["sx"]), float(r["sy"])
    ext = [x0, x0 + w * sx, y0 + h * sy, y0]
    ax.imshow(codes, cmap=cmap, vmin=0, vmax=vmax, extent=ext, interpolation="nearest")
    muns[muns["cd_mun"] == cd].boundary.plot(ax=ax, color=style.INK, linewidth=0.6)
    cx, cy = (ext[0] + ext[1]) / 2, (ext[2] + ext[3]) / 2
    lat = np.cos(np.radians(cy))
    hw = half_w or (ext[1] - ext[0]) / 2
    hh = half_h or (ext[3] - ext[2]) / 2
    ax.set_xlim(cx - hw, cx + hw)
    ax.set_ylim(cy - hh, cy + hh)
    ax.set_aspect(1 / lat)
    ax.axis("off")
    # scale bar
    span_km = 2 * hw * 111.32 * lat
    km = next(k for k in (20, 10, 5, 2, 1) if k <= span_km / 4)
    xs, ys = cx - hw * 0.94, cy - hh * 0.94
    ax.plot([xs, xs + km / (111.32 * lat)], [ys, ys], color=style.INK, lw=2, solid_capstyle="butt")
    ax.text(xs + km / (111.32 * lat) / 2, ys + hh * 0.025, f"{km} km", ha="center", va="bottom", fontsize=8,
            color=style.INK)
    return (ext[1] - ext[0]) / 2, (ext[3] - ext[2]) / 2


def case_map(rasters, rows, muns, case, out, start=1985, end=2023, source=NATIONAL_SOURCE):
    """Urban land in `start` and new urban land by `end`, colored by its `start` cover, in one or two municipalities."""
    n = len(rasters)
    fig, axes = plt.subplots(1, n, figsize=(10.5, 9.2) if n == 1 else (12.5, 8.6), squeeze=False)
    fig.subplots_adjust(left=0.03, right=0.97, top=0.8 if n == 1 else 0.78, bottom=0.15, wspace=0.05)
    if n == 1:
        _case_axes(axes[0, 0], rasters[0], muns, case["codes"][0])
    else:
        import numpy as np
        sizes = [(_r["codes"].shape[1] * float(_r["sx"]) / 2, _r["codes"].shape[0] * abs(float(_r["sy"])) / 2)
                 for _r in rasters]
        hw, hh = max(s[0] for s in sizes), max(s[1] for s in sizes)
        for ax, r, row, cd in zip(axes[0], rasters, rows, case["codes"]):
            _case_axes(ax, r, muns, cd, hw, hh)
            ax.set_title(f"{row['nm_mun']} ({row['sigla_uf']}): {row['coastal_ecosystems_km2']:.1f} km², "
                         f"{row['coastal_ecosystems_pct']:.0f}% of {row['new_urban_km2']:.0f} km²",
                         loc="left", fontsize=9.5, fontweight="semibold", color=style.INK)
    handles = [Patch(facecolor=style.RUST, label=f"Urban in {start}")]
    handles += [Patch(facecolor=COVER[name], label=f"New urban, was {name.lower()}") for name in COASTAL]
    handles += [Patch(facecolor=style.PEACH, label="New urban, was other cover"),
                Patch(facecolor=style.GREY, label="Water")]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.045), ncol=4, fontsize=8.5,
               handlelength=1.1, handleheight=1.1, columnspacing=1.4)
    if n == 1:
        r = rows[0]
        sub = (f"Urban land in {start} and the land that became urban by {end}, by what it was in {start}.\n"
               f"{r['coastal_ecosystems_km2']:.1f} km² of coastal ecosystem became urban, {r['coastal_ecosystems_pct']:.0f}% "
               f"of {r['new_urban_km2']:.0f} km² of new urban land in the municipality. Line: municipal boundary.")
    else:
        sub = (f"Urban land in {start} and the land that became urban by {end}, by what it was in {start}.\n"
               "Titles: coastal ecosystem that became urban and its share of the new urban land. Same scale.")
    style.header(fig, case["title"], sub)
    style.footer(fig, source)
    style.save(fig, out)
