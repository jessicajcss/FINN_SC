#!/usr/bin/env python3
"""tools/study_area_map_est.py - Figure 1 of the ES&T manuscript: study area with land use and land cover of 2023.

The main map names no country. The neighbouring Brazilian states carry their labels (PR, RS), the third entry of the
key "Boundaries" reads "Other boundaries", and the title "South America" stands above the inset box, which keeps the
label BRAZIL. Every text is 8 pt or more.

Inputs (all in the repository), as tools/study_area_map.py:
  data/external/mapbiomas_c10_lulc2023_SC_120m.npz, mapbiomas_c10_lulc2023_SC_class_areas.csv,
  data/inputs/SC_Municipios_2024.shp (IBGE), data/external/sc_municipios_2024_atributos.csv (mesoregions),
  data/external/ibge_br_uf_2024_simplified.geojson, data/external/ibge_america_do_sul_2021_simplified.geojson
Output: results/figures/EST_Fig01_study_area.png (or the folder given as first argument). No table is written.
Usage: python tools/study_area_map_est.py [out_dir]
"""
import math, sys
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FuncFormatter
import shapely
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'python'))
from finn_sc import figcheck  # noqa: E402
from finn_sc.cartography import north_rose  # noqa: E402
EXT = ROOT / 'data' / 'external'
FIG = ROOT / 'results' / 'figures'
YEAR, COLL, LAT0 = 2023, '10.1', -27.6
FS = 8                                   # smallest text size, in points, at the size of the figure

GROUPS = [  # key, class ids, colour (MapBiomas C10), EN label   (tools/study_area_map.py)
    ('forest', [3, 5, 49], '#1f8d49', 'Forest formation'),
    ('grass', [12], '#d6bc74', 'Grassland'),
    ('wet', [11, 29, 32, 50], '#519799', 'Other non-forest\nformations'),
    ('silv', [9], '#7a5900', 'Forest plantation'),
    ('past', [15], '#edde8e', 'Pasture'),
    ('crop', [39, 40, 41], '#f54ca9', 'Temporary crops'),
    ('mosaic', [21], '#ffefc3', 'Mosaic of uses'),
    ('urban', [24], '#d4271e', 'Urban area'),
    ('nonveg', [23, 25, 30, 75], '#ffa07a', 'Other non-vegetated\nareas'),
    ('water', [33, 31], '#2532e4', 'Water'),
]
CITIES = ['Florianópolis', 'Joinville', 'Blumenau', 'Chapecó', 'Lages', 'Criciúma', 'Caçador', 'São Joaquim']
MESO_LAB = {'Oeste Catarinense': ((-52.55, -26.62), ['Oeste Catarinense']),
            'Norte Catarinense': ((-50.05, -26.42), ['Norte Catarinense', 'Norte\nCatarinense']),
            'Serrana': ((-50.75, -27.62), ['Serrana']),
            'Vale do Itajaí': ((-49.62, -27.18), ['Vale do Itajaí', 'Vale do\nItajaí']),
            'Grande Florianópolis': ((-48.93, -27.42), ['Grande\nFlorianópolis']),
            'Sul Catarinense': ((-49.20, -28.42), ['Sul\nCatarinense', 'Sul Catarinense'])}
CITY_CAND = [(5, 2, 'left'), (-5, 2, 'right'), (0, 5, 'center'), (0, -11, 'center'), (5, -9, 'left'), (-5, -9, 'right'),
             (7, 7, 'left'), (-7, 7, 'right')]
CITY_FIRST = {'Florianópolis': [(-6, -3, 'right')], 'Joinville': [(-5, 2, 'right')], 'Criciúma': [(-5, 2, 'right')]}
XLIM, YLIM = (-53.95, -48.15), (-29.45, -25.82)
OCEAN, LAND, EDGE = '#dfe9f3', '#ebebeb', '#ffffff'
halo = [pe.withStroke(linewidth=1.8, foreground='white')]


def load():
    z = np.load(EXT / f'mapbiomas_c10_lulc{YEAR}_SC_120m.npz')
    a, inside, t = z['a'], z['inside'], z['transform']
    lut = np.full(256, -1, dtype=int)
    for k, (_, ids, *_r) in enumerate(GROUPS):
        lut[ids] = k
    g = lut[a].astype(float)
    g[(~inside) | (g < 0)] = np.nan          # outside the state, and class 0 (sea inside the IBGE limit), transparent
    extent = (t[2], t[2] + t[0] * a.shape[1], t[5] + t[4] * a.shape[0], t[5])
    areas = pd.read_csv(EXT / f'mapbiomas_c10_lulc{YEAR}_SC_class_areas.csv')
    pct = {key: areas[areas.class_id.isin(ids)].pct_classified.sum() for key, ids, *_r in GROUPS}
    assert abs(sum(pct.values()) - 100) < 0.01, sum(pct.values())
    return g, extent, pct


def main(out_dir=FIG):
    matplotlib.rcdefaults(); plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': FS})
    g, extent, pct = load()
    mun = gpd.read_file(ROOT / 'data' / 'inputs' / 'SC_Municipios_2024.shp', encoding='cp1252').to_crs(4674)
    meso = pd.read_csv(EXT / 'sc_municipios_2024_atributos.csv').set_index('NM_MUN').mesorregiao
    mun['meso'] = mun.NM_MUN.map(meso)
    state = mun.dissolve(); mesog = mun.dissolve(by='meso').reset_index()
    uf = gpd.read_file(EXT / 'ibge_br_uf_2024_simplified.geojson').to_crs(4674)
    sa = gpd.read_file(EXT / 'ibge_america_do_sul_2021_simplified.geojson').to_crs(4674)
    sc = state.geometry.iloc[0]

    W, H = 6.5, 6.10
    fig = plt.figure(figsize=(W, H), dpi=400)
    ax = fig.add_axes([0.078, 1.855 / H, 0.916, 4.2049 / H]); ax.set_anchor('N')     # map as large as in v25 (4.2 in high)
    ax.set_facecolor(OCEAN)
    sa.plot(ax=ax, color=LAND, edgecolor=EDGE, lw=0.6)
    state.plot(ax=ax, color=OCEAN, lw=0, zorder=1.5)          # bays inside the IBGE limit (no MapBiomas class) appear as water
    uf[uf.SIGLA_UF != 'SC'].plot(ax=ax, color=LAND, edgecolor='#bdbdbd', lw=0.5)
    cmap = ListedColormap([c for _, _, c, *_r in GROUPS])
    ax.imshow(g, extent=extent, cmap=cmap, vmin=-0.5, vmax=len(GROUPS) - 0.5, interpolation='nearest', zorder=2)
    mesog.boundary.plot(ax=ax, color='0.15', lw=0.45, zorder=3)
    state.boundary.plot(ax=ax, color='0.05', lw=0.8, zorder=4)
    pts = mun.set_index('NM_MUN').loc[CITIES].geometry.representative_point()
    for name, p in pts.items():
        cap = name == 'Florianópolis'
        ax.plot(p.x, p.y, marker='*' if cap else 'o', ms=7 if cap else 3.2, mfc='k' if not cap else '#ffd400', mec='k', mew=0.5, zorder=7)
    ax.set_xlim(*XLIM); ax.set_ylim(*YLIM); ax.set_aspect(1 / math.cos(math.radians(LAT0)))
    deg = FuncFormatter(lambda v, _: (f'{v:g}°').replace('-', '−'))
    ax.xaxis.set_major_formatter(deg); ax.yaxis.set_major_formatter(deg)
    ax.set_xticks(np.arange(-53, -48.5, 1)); ax.set_yticks(np.arange(-29, -25.9, 1))
    ax.tick_params(labelsize=FS, direction='in', top=True, right=True, length=3, pad=2.5)
    ax.grid(color='0.55', lw=0.25, ls=':', zorder=1)
    ax.set_xlabel('Longitude (°)', fontsize=FS, labelpad=1.5); ax.set_ylabel('Latitude (°)', fontsize=FS, labelpad=1.5)
    labels = {}
    for lab, (x, y) in (('PR', (-51.3, -25.95)), ('RS', (-51.9, -29.1))):
        labels['region ' + lab] = ax.text(x, y, lab, fontsize=FS, color='0.45', ha='left', va='center', zorder=5)
    # scale bar over the ocean in the bottom-right corner, with the north rose above its right end
    lat_sb, x1, hb = -29.36, -48.45, 0.03
    dlon = 100 / (111.32 * math.cos(math.radians(lat_sb)))
    x0 = x1 - dlon
    bar = []
    for k in range(4):
        bar.append(ax.add_patch(Rectangle((x0 + k * dlon / 4, lat_sb), dlon / 4, hb, facecolor='k' if k % 2 == 0 else 'w',
                                          edgecolor='k', lw=0.4, zorder=8)))
    for k, lab in ((0, '0'), (2, '50'), (4, '100 km')):
        labels[f'scale {lab}'] = ax.annotate(lab, (x0 + k * dlon / 4, lat_sb + hb), xytext=(0, 2), textcoords='offset points',
                                             ha='center', va='bottom', fontsize=FS, zorder=8)
    rose = 14
    for name, art in north_rose(ax, x1, lat_sb + hb, size=rose, dy=2.0 + 1.25 * FS + 3.0 + 0.62 * rose, dx=-0.62 * rose,
                                fontsize=FS):
        if name == 'north N':
            art.xyann = (art.xyann[0], art.xyann[1] + 1.0)     # a little more room between the rose and the 8 pt letter
        labels[name] = art
    # inset: South America, inside the map frame, over Rio Grande do Sul
    ax.apply_aspect(); pm = ax.get_position()
    iw = 1.15 / W; ih = iw * W * (69.5 / math.cos(math.radians(-20)) / 48) / H
    axi = fig.add_axes([pm.x0 + 0.012 * pm.width, pm.y0 + 0.018 * pm.height, iw, ih])
    axi.set_facecolor(OCEAN)
    sa.plot(ax=axi, color='#d9d9d9', edgecolor='white', lw=0.3)
    uf.plot(ax=axi, color='#bdbdbd', edgecolor='white', lw=0.25)
    uf[uf.SIGLA_UF == 'SC'].plot(ax=axi, color='#c0392b', edgecolor='#c0392b', lw=0.4)
    axi.add_patch(Rectangle((XLIM[0], YLIM[0]), XLIM[1] - XLIM[0], YLIM[1] - YLIM[0], fill=False, edgecolor='k', lw=0.6))
    axi.set_xlim(-82, -34); axi.set_ylim(-56, 13.5); axi.set_aspect(1 / math.cos(math.radians(-20)))
    axi.set_xticks([]); axi.set_yticks([]); axi.set_xlabel(''); axi.set_ylabel('')
    inset_title = axi.text(0.0, 1.0, 'South America', transform=axi.transAxes, fontsize=FS, va='bottom', ha='left',
                           zorder=10)                       # above the box, from its left edge
    inset_title.set_position((0.0, 1.0 + 2.0 / (ih * H * 72)))  # 2 pt of air between the box and the title
    labels['inset title'] = inset_title
    axi.text(-52.5, -9.0, 'BRAZIL', fontsize=FS, color='0.25', ha='center', va='center')
    for s in axi.spines.values():
        s.set_linewidth(0.6)
    axi.set_zorder(9)
    # keys under the map, by kind of feature: land-cover classes (areas), boundaries (lines), localities (points)
    axl = fig.add_axes([0.012, 0.03 / H, 0.976, 1.50 / H]); axl.axis('off')
    order = sorted(range(len(GROUPS)), key=lambda k: -pct[GROUPS[k][0]])
    kw = dict(frameon=False, fontsize=FS, borderaxespad=0, labelspacing=0.38, handletextpad=0.6, alignment='left',
              title_fontproperties={'size': FS, 'weight': 'bold'})
    hcls = [Patch(facecolor=GROUPS[k][2], edgecolor='0.4', lw=0.3, label=f'{GROUPS[k][3]} ({pct[GROUPS[k][0]]:.1f}%)')
            for k in order]
    leg = axl.legend(handles=hcls, loc='upper left', bbox_to_anchor=(0.0, 1.0), ncols=2, handlelength=1.5, handleheight=0.9,
                     columnspacing=2.6, title=f'Land use and land cover, {YEAR} (% of classified area)', **kw)
    axl.add_artist(leg)
    hbnd = [Line2D([], [], color='0.05', lw=0.9, label='State of Santa Catarina'),
            Line2D([], [], color='0.15', lw=0.5, label='Mesoregion'),
            Line2D([], [], color='#bdbdbd', lw=0.7, label='Other boundaries')]
    leg2 = axl.legend(handles=hbnd, loc='upper left', bbox_to_anchor=(0.655, 1.0), ncols=1, handlelength=1.5,
                      title='Boundaries', **kw)
    axl.add_artist(leg2)
    hloc = [Line2D([], [], marker='*', ls='', ms=7, mfc='#ffd400', mec='k', mew=0.5, label='State capital'),
            Line2D([], [], marker='o', ls='', ms=3.2, mfc='k', mec='k', label='Municipal seat\n(approximate location)')]
    leg3 = axl.legend(handles=hloc, loc='upper left', bbox_to_anchor=(0.655, 0.47), ncols=1, handlelength=1.5,
                      title='Localities', **kw)

    # ---- label placement and layout check (display coordinates; finn_sc.figcheck), as in tools/study_area_map.py
    r = figcheck.renderer(fig)
    tr = lambda geom: figcheck.to_display(ax, geom)
    view = box(XLIM[0], YLIM[0], XLIM[1], YLIM[1])
    neigh = shapely.union_all([gm.boundary for gm in uf[uf.SIGLA_UF != 'SC'].geometry] + [gm.boundary for gm in sa.geometry])
    meso_lines = shapely.union_all([gm.boundary for gm in mesog.geometry]).difference(sc.boundary.buffer(0.003))
    feats = {'state boundary': tr(sc.boundary.intersection(view)),
             'mesoregion boundaries': tr(meso_lines.intersection(view)),
             'neighbour boundaries': tr(neigh.intersection(view).difference(sc.buffer(0.03))),
             'land': tr(shapely.union_all(list(sa.geometry)).intersection(view)),
             'Santa Catarina': tr(sc),
             'city markers': figcheck.points_display(ax, [(p.x, p.y) for p in pts], 4.0 * fig.dpi / 72)}
    frames = {'map': figcheck.bbox(ax, r, pad=-2), 'figure': box(0, 0, fig.bbox.width, fig.bbox.height)}
    inner = ['state boundary', 'mesoregion boundaries', 'city markers', 'neighbour boundaries']
    inset_box = figcheck.bbox(axi, r, pad=2.0)
    placed = [figcheck.bbox(a_, r, pad=1.5) for a_ in labels.values()] + [figcheck.bbox(b_, r, pad=1.5) for b_ in bar] + [inset_box]
    # ocean label: over the Atlantic, clear of the land, the scale bar and the north rose
    oc = [(tx, x, y) for tx in ('Atlantic Ocean', 'Atlantic\nOcean')
          for y in np.arange(-29.22, -28.20, 0.02) for x in np.arange(-49.30, -48.40, 0.02)]
    oc.sort(key=lambda c: (len(c[0].splitlines()), (c[1] + 48.75) ** 2 + (c[2] + 29.05) ** 2))
    make = lambda c: ax.text(c[1], c[2], c[0], fontsize=FS, style='italic', color='#3a6a96', ha='center', va='center',
                             zorder=5, linespacing=1.05)
    art, gbox, i = figcheck.place_first_free(make, oc, r, [feats['land']], placed, frames['map'])
    labels['ocean'] = art; placed.append(gbox)
    for name, p in pts.items():
        cands = CITY_FIRST.get(name, []) + CITY_CAND
        make = lambda c, p=p, name=name: ax.annotate(name, (p.x, p.y), xytext=c[:2], textcoords='offset points', fontsize=FS,
                                                     ha=c[2], va='bottom' if c[1] >= 0 else 'top', zorder=7, path_effects=halo)
        art, gbox, i = figcheck.place_first_free(make, cands, r, [feats[f] for f in inner], placed, frames['map'])
        labels['city ' + name] = art; placed.append(gbox)
    for name, ((lx, ly), texts) in MESO_LAB.items():
        cands = [(tx, lx + dx * 1.13, ly + dy) for tx in texts
                 for dx, dy in figcheck.ring_offsets([0.04, 0.08, 0.12, 0.16, 0.20, 0.26, 0.32])]
        make = lambda c: ax.text(c[1], c[2], c[0], fontsize=FS, style='italic', color='0.1', ha='center', va='center', zorder=6,
                                 path_effects=halo, linespacing=1.05)
        art, gbox, i = figcheck.place_first_free(make, cands, r, [feats[f] for f in inner], placed, frames['map'])
        labels['meso ' + name] = art; placed.append(gbox)
    lab = {}
    for k, art in labels.items():
        if k.startswith(('meso ', 'city ')):
            lab[k] = (figcheck.bbox(art, r, pad=1.5), inner, 'map')
        elif k == 'ocean' or k.startswith('north'):
            lab[k] = (figcheck.bbox(art, r, pad=1.5), ['land'], 'map')
        else:
            lab[k] = (figcheck.bbox(art, r, pad=1.5), ['Santa Catarina', 'neighbour boundaries'], 'map')
    lab['scale bar'] = (shapely.union_all([figcheck.bbox(b_, r, pad=1.0) for b_ in bar]), ['Santa Catarina', 'neighbour boundaries'], 'map')
    for nm_, lg_ in (('key classes', leg), ('key boundaries', leg2), ('key localities', leg3)):
        lab[nm_] = (figcheck.bbox(lg_, r, pad=1.0), [], 'figure')
    lab['inset'] = (figcheck.bbox(axi, r, pad=1.0), ['Santa Catarina'], 'map')
    lab['y label'] = (figcheck.bbox(ax.yaxis.label, r, pad=1.0), [], 'figure')
    lab['x label'] = (figcheck.bbox(ax.xaxis.label, r, pad=1.0), [], 'figure')
    for t_ in ax.get_yticklabels():
        if t_.get_text():
            lab['tick ' + t_.get_text()] = (figcheck.bbox(t_, r, pad=0.5), [], 'figure')
    ignore = [(a, b) for a in lab for b in lab if a.startswith('north') and b.startswith('north')] + \
             [('scale bar', k) for k in lab if k.startswith('scale ')]   # pieces of the rose; bar and its labels
    figcheck.report('Figure 1 (v29)', figcheck.check(lab, feats, frames, ignore_pairs=ignore))
    out = Path(out_dir) / 'EST_Fig01_study_area.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=400, facecolor='white')
    print('written', out, {GROUPS[k][0]: round(pct[GROUPS[k][0]], 2) for k in order})
    return fig, out


if __name__ == '__main__':
    f, _ = main(sys.argv[1] if len(sys.argv) > 1 else FIG)
    plt.close(f)
