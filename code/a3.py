"""ECO346 A3. Run from the repo root:  python code/a3.py
Needs: pandas geopandas pyogrio matplotlib"""
import sys
import numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
REG = int(sys.argv[1]) if len(sys.argv) > 1 else 83  # FA24-BED-083
SRC = "Source: OWID energy data; Natural Earth map"
EE, WM = "EPSG:8857", "EPSG:3857"

world = gpd.read_file(BASE + "geo/world_ne110.gpkg")
owid = pd.read_csv(BASE + "external/owid_energy_solar.csv")
countries = pd.read_csv(BASE + "countries.csv")
wdi = pd.read_csv(BASE + "wdi_multi.csv")

def year(y):
    d = owid[(owid.year == y) & owid.solar_share_elec.notna()]
    return d[d.iso_code.notna() & ~d.iso_code.fillna("").str.startswith("OWID_")]

d23, d13 = year(2023), year(2013)
print("Q1.1 countries:", len(d23))
for key in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]:
    print("Q1.2", key, world[key].isin(d23.iso_code).sum())
KEY = max(["ISO_A3", "ISO_A3_EH", "ADM0_A3"], key=lambda k: world[k].isin(d23.iso_code).sum())
no_value = world[~world[KEY].isin(d23.iso_code) & (world.ADMIN != "Antarctica")]
no_unit = d23[~d23.iso_code.isin(world[KEY])]
print("Best key:", KEY)
print("Q1.3 units with no value:", len(no_value), sorted(no_value.ADMIN))
print("Q1.3 data rows with no unit:", len(no_unit), sorted(no_unit.country))
print("ISO_A3 = -99:", sorted(world[world.ISO_A3 == "-99"].ADMIN))

m = world.merge(d23[["iso_code", "solar_share_elec"]], left_on=KEY, right_on="iso_code", how="left")
change = d23.merge(d13, on="iso_code", suffixes=("", "_13"))
change["change"] = change.solar_share_elec - change.solar_share_elec_13
m = m.merge(change[["iso_code", "change"]], on="iso_code", how="left")
on_map = m[m.change.notna() & (m.ADMIN != "Antarctica")]
top = on_map.loc[on_map.change.idxmax()]
print("Q3.1 with change:", len(on_map), "falls:", (on_map.change < 0).sum(),
      "zero:", (on_map.change == 0).sum(), "largest:", top.ADMIN, round(top.change, 2))

if REG is not None:
    k = (REG - 1) % 217 + 1
    f = countries.iloc[k - 1]
    v = d23.loc[d23.iso_code == f.iso3, "solar_share_elec"]
    c = change.loc[change.iso_code == f.iso3, "change"]
    print(f"Q1.4 focus k={k}: {f.country} ({f.iso3}); 2023:",
          round(v.iloc[0], 2) if len(v) else "no value",
          "; map unit:", bool((world[KEY] == f.iso3).any()))
    print("Q3.1 focus change:", round(c.iloc[0], 2) if len(c) else "no change can be computed")

land = m[m.ADMIN != "Antarctica"]

# Q2.1
table = pd.DataFrame({name: land.to_crs(crs).area.groupby(land.CONTINENT).sum()
                      for name, crs in [("Web Mercator", WM), ("Equal Earth", EE)]})
table = (100 * table / table.sum()).round(1)
print("Q2.1\n", table.to_string())

def draw(ax, column, crs, title, cmap, label, norm=None):
    g = land.to_crs(crs)
    norm = norm or matplotlib.colors.Normalize(g[column].min(), g[column].max())
    g.plot(column=column, ax=ax, cmap=cmap, norm=norm, edgecolor="black", linewidth=0.25,
           legend=True, legend_kwds={"label": label, "orientation": "horizontal", "shrink": 0.6, "pad": 0.02},
           missing_kwds={"color": "lightgray", "label": "No data"})
    ax.legend(handles=[matplotlib.patches.Patch(color="lightgray", label="No data")], loc="lower left")
    ax.set_title(title, fontsize=11)
    ax.set_axis_off()

def save(fig, name):
    fig.savefig(f"figures/{name}.svg", bbox_inches="tight")
    fig.savefig(f"/tmp/{name}.png", bbox_inches="tight", dpi=70)
    plt.close(fig)

LAB = "Solar share of electricity (%)"
T = "Solar share of electricity, 2023\n{} projection. " + SRC

fig, ax = plt.subplots(figsize=(11, 6.5))
draw(ax, "solar_share_elec", EE, T.format("Equal Earth (EPSG:8857)"), "YlOrRd", LAB)
save(fig, "q1_solar_2023")

fig, axes = plt.subplots(1, 2, figsize=(17, 8))
draw(axes[0], "solar_share_elec", WM, T.format("Web Mercator (EPSG:3857)"), "YlOrRd", LAB)
draw(axes[1], "solar_share_elec", EE, T.format("Equal Earth (EPSG:8857)"), "YlOrRd", LAB)
save(fig, "q2_projections")

# Q3: diverging only if there are meaningful values on both sides of zero
falls = (on_map.change < 0).sum()
cmap, norm = "YlGnBu", None
if falls > 0.1 * len(on_map):
    cmap = "RdBu"
    norm = matplotlib.colors.TwoSlopeNorm(0, on_map.change.min(), on_map.change.max())
elif on_map.change.min() < 0:
    norm = matplotlib.colors.Normalize(on_map.change.min(), on_map.change.max())
print("Palette:", cmap, "range:", round(on_map.change.min(), 2), round(on_map.change.max(), 2))
fig, ax = plt.subplots(figsize=(11, 6.5))
draw(ax, "change", EE, "Change in solar share of electricity, 2013 to 2023\nEqual Earth (EPSG:8857) projection. " + SRC,
     cmap, "Change (percentage points)", norm)
save(fig, "q3_change")

# Bonus: Dorling cartogram (circles pushed apart until they do not overlap)
pop = wdi[wdi.year == 2023][["iso3", "pop"]].dropna()
b = land.to_crs(EE).merge(pop, left_on=KEY, right_on="iso3")
p = b.geometry.representative_point()
xy = np.c_[p.x, p.y]
home = xy.copy()
r = np.sqrt(b["pop"].to_numpy() / b["pop"].sum() * 9e13 / np.pi)
for it in range(1500):
    diff = xy[:, None] - xy[None, :]
    dist = np.hypot(diff[..., 0], diff[..., 1])
    np.fill_diagonal(dist, np.inf)
    over = np.maximum(r[:, None] + r[None, :] - dist, 0)
    xy = xy + (diff / dist[..., None] * over[..., None]).sum(1) * 0.3
    if it < 1000:
        xy += (home - xy) * 0.005
fig, ax = plt.subplots(figsize=(13, 8))
vals = b.solar_share_elec
nm = matplotlib.colors.Normalize(0, vals.max())
for (x, y), rad, v, iso in zip(xy, r, vals, b[KEY]):
    ax.add_patch(plt.Circle((x, y), rad, color="lightgray" if pd.isna(v) else plt.cm.YlOrRd(nm(v)), ec="black", lw=0.3))
    if rad > 4e5:
        ax.text(x, y, iso, ha="center", va="center", fontsize=7)
ax.autoscale_view(); ax.set_aspect("equal"); ax.set_axis_off()
ax.set_title("Solar share of electricity, 2023 (Dorling cartogram, circle area = 2023 population)\n"
             "Positions from Equal Earth (EPSG:8857). Sources: OWID, World Bank WDI, Natural Earth")
fig.colorbar(plt.cm.ScalarMappable(nm, "YlOrRd"), ax=ax, orientation="horizontal", shrink=0.5, label=LAB)
ax.legend(handles=[matplotlib.patches.Patch(color="lightgray", label="No data")], loc="lower left")
save(fig, "bonus_dorling")
