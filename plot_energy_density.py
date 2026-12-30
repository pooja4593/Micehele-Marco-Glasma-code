# ==============================================================================================
# Added by Pooja (30.12.2026): plot of the glasma energy density ε(x, y) at the final time, one plot per event,
# with the final heavy quarks (HQs) of the same event as red dots
#
# Reads : Energy_Density/Energy_Density_Final_Event{n}.csv   (x, y, ε, P_T, P_L)
#         HQs/HQ_Final_Distribution/HQ_Final_X_P_Event{n}.csv   (only x, y are used)
# Writes: Energy_Density/Energy_Density_Final_Event{n}.png
#
# Runs automatically from MASTER_CODE.py, or by hand inside an output folder:
#         python ../plot_energy_density.py
# ==============================================================================================
import glob, os
import numpy as np
import matplotlib
matplotlib.use("Agg")                                       # no window, only files
import matplotlib.pyplot as plt
from plot_labels import LATTICE, TIMES, TIMES_GLASMA, FLAVOR  # text of the labels: lattice, times, charm/beauty

MAX_DOTS = 300                                              # with thousands of HQs the dots would hide the map: draw at most this many

files = sorted(glob.glob("Energy_Density/Energy_Density_Final_Event*.csv"))
if not files:
    raise SystemExit("No files Energy_Density/Energy_Density_Final_Event*.csv found")

for file in files:
    event = file.split("Event")[-1].replace(".csv", "")     # event number, from the file name
    x, y, eps = np.loadtxt(file, delimiter=",", skiprows=1, usecols=(0, 1, 2), unpack=True)

    # The file has one row per lattice point: put ε back on the (x, y) grid
    x_grid, y_grid = np.unique(x), np.unique(y)
    eps_grid = eps.reshape(len(x_grid), len(y_grid))        # first index = x, second index = y

    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    # .T because pcolormesh wants the rows along y and the columns along x
    image = ax.pcolormesh(x_grid, y_grid, eps_grid.T, shading="nearest", cmap="viridis", vmin=0)
    fig.colorbar(image, label=r"$\varepsilon$ [GeV/fm$^3$]")

    # Final HQs of the same event (skipped if the file does not exist, e.g. HQUARKS = "no")
    title   = rf"Event {event} at $\tau_f$" "\n" + LATTICE + "\n" + TIMES_GLASMA      # map without HQs
    file_HQ = f"HQs/HQ_Final_Distribution/HQ_Final_X_P_Event{event}.csv"
    if os.path.exists(file_HQ):
        x_HQ, y_HQ = np.loadtxt(file_HQ, delimiter=",", skiprows=1, usecols=(0, 1), unpack=True)
        N_HQs = len(x_HQ)
        show  = np.unique(np.linspace(0, N_HQs - 1, min(N_HQs, MAX_DOTS)).astype(int))    # rows to draw, evenly spread over the file
        label = f"final {FLAVOR} ({N_HQs})" if len(show) == N_HQs else f"final {FLAVOR} ({len(show)} of {N_HQs} shown)"
        ax.scatter(x_HQ[show], y_HQ[show], s=22, color="red", edgecolors="white", linewidths=0.6, label=label)
        ax.legend(loc="lower right")
        title = rf"Event {event} at $\tau_f$,  {FLAVOR}" "\n" + LATTICE + "\n" + TIMES       # map with HQs: add flavour and τ_form

    ax.set_xlabel(r"$x$ [fm]")
    ax.set_ylabel(r"$y$ [fm]")
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(file.replace(".csv", ".png"), dpi=200)
    plt.close(fig)

print(f"{len(files)} energy density plots saved in Energy_Density/")
