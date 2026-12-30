# ==============================================================================================
# Added by Pooja (30.12.2026): ROW-BY-ROW average of the HQ files over all events
#
# !!! CAUTION: NOT PHYSICAL HQs. Made only in case a collaborator asks for it. !!!
#     Row i of Event 1 and row i of Event 2 are two unrelated HQs. Their average is not a real HQ:
#       - momenta of opposite sign cancel ⟹ p_x, p_y, p_T become too small (~ 1/√N_events)
#       - positions move towards the centre of the box, away from the hotspots
#       - the mass-shell relation p_τ² = m² + p_x² + p_y² + (τ·p^η)² is no longer true
#     For physics use:  HQs/HQ_Final_Distribution/HQ_Final_X_P_Event{n}.csv   (real HQs, event by event)
#                       HQs/HQ_Comparison/HQ_average_*.csv                    (correct average: bin by bin)
#
# Writes in HQs/HQs_Average/ (this folder can be deleted, nothing else uses it):
#     HQs_Initial_Average.csv, HQs_Final_Average.csv     same 10 columns as the event files
#     Energy_Density_Final_Average.csv                       ε, P_T, P_L averaged at each lattice point (this average is fine)
#     HQ_Initial.png, HQ_Final.png, HQ_Initial_and_Final.png, HQ_pT.png, Energy_Density_Final_Average.png
#
# Runs automatically from MASTER_CODE.py, or by hand inside an output folder:
#         python ../average_HQ_rows.py
# ==============================================================================================
import glob, os
import numpy as np
import matplotlib
matplotlib.use("Agg")                                       # no window, only files
import matplotlib.pyplot as plt
from plot_labels import LATTICE, TIMES, FLAVOR                # text of the labels: lattice, times, charm/beauty

OUT = "HQs/HQs_Average"

FILE_INI = "HQs/HQ_Initial_Distribution/HQ_Initialtauform_X_P_Event{}.csv"     # {} = event number
FILE_FIN = "HQs/HQ_Final_Distribution/HQ_Final_X_P_Event{}.csv"
FILE_EPS = "Energy_Density/Energy_Density_Final_Event{}.csv"

# --- Find the complete events ---
# If the simulation of an event crashes, its final file is missing. Such an event is skipped with a warning,
# and all the other events are still used. Initial and final files are paired by their event number.
def event_numbers(pattern):
    return {int(f.split("Event")[-1].replace(".csv", "")) for f in glob.glob(pattern)}      # "..._Event12.csv" → 12

events_ini = event_numbers(FILE_INI.format("*"))
events_fin = event_numbers(FILE_FIN.format("*"))
events     = sorted(events_ini & events_fin)                # events with both files
skipped    = sorted(events_ini ^ events_fin)                # events with only one of the two files
if skipped:
    print(f"WARNING: skipped event(s) {skipped}: the initial or the final file is missing")
N_events = len(events)                                      # only the complete events are counted in the averages
if N_events == 0:
    raise SystemExit("No event has both the initial and the final HQ file: nothing to average")

# --- Read these events: array with shape (N_events, N_rows, N_columns) ---
def read(file, numbers):
    return np.array([np.loadtxt(file.format(n), delimiter=",", skiprows=1) for n in numbers])

all_initial = read(FILE_INI, events)
all_final   = read(FILE_FIN, events)
os.makedirs(OUT, exist_ok=True)                             # create the folder only if there is data

# --- Average row i over the events (axis 0 = events) ---
initial = all_initial.mean(axis=0)
final   = all_final.mean(axis=0)
N_HQs   = len(initial)

# --- Data files. All header lines start with '#', so np.loadtxt(file, delimiter=",") skips them ---
caution = (f"CAUTION: row-by-row average over {N_events} events. These rows are NOT real HQs (momenta cancel, mass shell not valid).\n"
           "For physics use the event-by-event files HQ_Final_X_P_Event{n}.csv\n")
columns = "x [fm],y [fm],z [fm],eta,px [GeV],py [GeV],pz [GeV],peta_up [GeV/fm],ptau [GeV],tau*peta_up [GeV]"
np.savetxt(f"{OUT}/HQs_Initial_Average.csv", initial, delimiter=",", header=caution + columns)
np.savetxt(f"{OUT}/HQs_Final_Average.csv",   final,   delimiter=",", header=caution + columns)

# --- Plots: same style as compare_HQ_Initial_Final.py ---
RED   = dict(fc=(1, 0, 0, 0.35),   ec="red",   lw=1, label="initial")
GREEN = dict(fc=(0, 0.6, 0, 0.35), ec="green", lw=1, label="final")
info  = (rf"ROW AVERAGE over $N_{{\rm events}} = {N_events}$  (not real HQs)" "\n"
         rf"{FLAVOR},  $N_{{\rm HQs}} = {N_HQs}$" "\n" + LATTICE + "\n" + TIMES)

variables = [(r"$x$ [fm]",     0, np.linspace(-1.5, 1.5, 31)),
             (r"$y$ [fm]",     1, np.linspace(-1.5, 1.5, 31)),
             (r"$p_x$ [GeV]",  4, np.linspace(-10, 10, 41)),
             (r"$p_y$ [GeV]",  5, np.linspace(-10, 10, 41))]

def make_plot(name, show_initial, show_final):
    fig, axes = plt.subplots(2, 2, figsize=(10, 8))
    for ax, (label, col, bins) in zip(axes.flat, variables):
        if show_initial:
            ax.hist(initial[:, col], bins, **RED)
        if show_final:
            ax.hist(final[:, col], bins, **GREEN)
        ax.set_xlabel(label)
        ax.set_ylabel("number of averaged rows")
        ax.legend()
    fig.suptitle(info)
    fig.tight_layout()
    fig.savefig(f"{OUT}/{name}.png", dpi=200)
    plt.close(fig)

make_plot("HQ_Initial",           True,  False)
make_plot("HQ_Final",             False, True)
make_plot("HQ_Initial_and_Final", True,  True)

# --- pT calculated from the averaged px, py ---
bin_width = 0.25                                            # [GeV]
bins      = np.arange(0, 10 + bin_width, bin_width)
w         = np.full(N_HQs, 1 / bin_width)                   # divided by the bin width: dN/dpT
fig, ax = plt.subplots(figsize=(7, 5))
ax.hist(np.hypot(initial[:, 4], initial[:, 5]), bins, weights=w, **RED)
ax.hist(np.hypot(final[:, 4],   final[:, 5]),   bins, weights=w, **GREEN)
ax.set_xlabel(r"$p_T$ from the averaged $p_x$, $p_y$ [GeV]")
ax.set_ylabel(r"$dN/dp_T$ [GeV$^{-1}$]")
ax.legend()
fig.suptitle(info)
fig.tight_layout()
fig.savefig(f"{OUT}/HQ_pT.png", dpi=200)
plt.close(fig)

# --- Energy density averaged at each lattice point, with the averaged final HQs as dots ---
all_eps = read(FILE_EPS, [n for n in events if os.path.exists(FILE_EPS.format(n))])      # same events as the HQs above
if len(all_eps) == N_events:
    eps_mean = all_eps.mean(axis=0)                         # x, y are the same in all the events: the mean does not change them
    np.savetxt(f"{OUT}/Energy_Density_Final_Average.csv", eps_mean, delimiter=",",
               header=f"Average over {N_events} events at each lattice point (events not rotated: the hotspots are smeared out)\n"
                      "x [fm],y [fm],energy density [GeV/fm^3],PT [GeV/fm^3],PL [GeV/fm^3]")
    x_grid, y_grid = np.unique(eps_mean[:, 0]), np.unique(eps_mean[:, 1])
    eps_grid = eps_mean[:, 2].reshape(len(x_grid), len(y_grid))

    fig, ax = plt.subplots(figsize=(6.5, 5.8))
    image = ax.pcolormesh(x_grid, y_grid, eps_grid.T, shading="nearest", cmap="viridis", vmin=0)
    fig.colorbar(image, label=r"average $\varepsilon$ [GeV/fm$^3$]")
    show = np.unique(np.linspace(0, N_HQs - 1, min(N_HQs, 300)).astype(int))    # at most 300 dots, otherwise they hide the map
    ax.scatter(final[show, 0], final[show, 1], s=22, color="red", edgecolors="white", linewidths=0.6,
               label=f"row-averaged final HQs ({len(show)} of {N_HQs} shown)")
    ax.legend(loc="lower right", fontsize=9)
    ax.set_xlabel(r"$x$ [fm]")
    ax.set_ylabel(r"$y$ [fm]")
    ax.set_aspect("equal")
    ax.set_title(rf"Average over $N_{{\rm events}} = {N_events}$ at $\tau_f$,  {FLAVOR}" "\n" + LATTICE + "\n" + TIMES, fontsize=11)
    fig.tight_layout()
    fig.savefig(f"{OUT}/Energy_Density_Final_Average.png", dpi=200)
    plt.close(fig)
else:
    print(f"Energy density files: {len(all_eps)}, events: {N_events}: average map not made")

print(f"Row averages over {N_events} events saved in {OUT}/   (CAUTION: not real HQs)")
