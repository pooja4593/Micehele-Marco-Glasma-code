# ==============================================================================================
# Added by Pooja (30.12.2026): simple histograms of the initial and final heavy quarks (HQs)
#
# Reads : HQs/HQ_Initial_Distribution/ and HQs/HQ_Final_Distribution/   (all events)
# Writes: HQs/HQ_Comparison/HQ_Initial.png            initial only
#         HQs/HQ_Comparison/HQ_Final.png              final only
#         HQs/HQ_Comparison/HQ_Initial_and_Final.png  both on the same plot
#         HQs/HQ_Comparison/HQ_pT.png                 pT, both on the same plot
#         HQs/HQ_Comparison/HQ_average_<x,y,px,py,pT>.csv   data files: distributions averaged over the events
#
# Runs automatically from MASTER_CODE.py, or by hand inside an output folder:
#         python ../compare_HQ_Initial_Final.py
# ==============================================================================================
import glob, os
import numpy as np
import matplotlib
matplotlib.use("Agg")                                       # no window, only files
import matplotlib.pyplot as plt
from plot_labels import LATTICE, TIMES, FLAVOR                # text of the labels: lattice, times, charm/beauty

FILE_INI = "HQs/HQ_Initial_Distribution/HQ_Initialtauform_X_P_Event{}.csv"     # {} = event number
FILE_FIN = "HQs/HQ_Final_Distribution/HQ_Final_X_P_Event{}.csv"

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
    raise SystemExit("No event has both the initial and the final HQ file: nothing to plot")

# --- Read these events and put all HQs together ---
initial = np.vstack([np.loadtxt(FILE_INI.format(n), delimiter=",", skiprows=1) for n in events])
final   = np.vstack([np.loadtxt(FILE_FIN.format(n), delimiter=",", skiprows=1) for n in events])

# --- Parameters written above each figure ---
N_HQs = len(initial) // N_events                            # HQs per event (quarks + antiquarks)
info  = (rf"{FLAVOR},  $N_{{\rm events}} = {N_events}$,  $N_{{\rm HQs}} = {N_HQs}$" "\n"
         + LATTICE + "\n" + TIMES)

# --- What to plot: (label, column in the file, bins) ---
variables = [(r"$x$ [fm]",    0, np.linspace(-1.5, 1.5, 31)),
             (r"$y$ [fm]",    1, np.linspace(-1.5, 1.5, 31)),
             (r"$p_x$ [GeV]",  4, np.linspace(-10, 10, 41)),
             (r"$p_y$ [GeV]",  5, np.linspace(-10, 10, 41))]

# --- One figure with 4 histograms: x, y, px, py ---
def make_plot(name, show_initial, show_final):
    fig, axes = plt.subplots(2, 2, figsize=(10, 8))
    for ax, (label, col, bins) in zip(axes.flat, variables):
        # weight 1/N_events ⟹ average number of HQs per event in each bin
        w = np.full(len(initial), 1 / N_events)
        if show_initial:
            ax.hist(initial[:, col], bins, weights=w, histtype="bar", fc=(1, 0, 0, 0.35), ec="red", lw=1, label="initial")       # red, 35% opaque
        if show_final:
            ax.hist(final[:, col], bins, weights=w, histtype="bar", fc=(0, 0.6, 0, 0.35), ec="green", lw=1, label="final")     # green, 35% opaque
        ax.set_xlabel(label)
        ax.set_ylabel(r"$N_{\rm HQs}$ per event")
        ax.legend()
    fig.suptitle(info)
    fig.tight_layout()
    fig.savefig(f"HQs/HQ_Comparison/{name}.png", dpi=200)
    plt.close(fig)

os.makedirs("HQs/HQ_Comparison", exist_ok=True)
make_plot("HQ_Initial",           True,  False)
make_plot("HQ_Final",             False, True)
make_plot("HQ_Initial_and_Final", True,  True)
# --- pT = √(px² + py²), initial and final together ---
pT_initial = np.sqrt(initial[:, 4]**2 + initial[:, 5]**2)       # [GeV]
pT_final   = np.sqrt(final[:, 4]**2 + final[:, 5]**2)           # [GeV]
bin_width  = 0.25                                               # [GeV], same as in Michele's analisi_hqs.py
bins       = np.arange(0, 10 + bin_width, bin_width)
w          = np.full(len(initial), 1 / (N_events * bin_width))  # average per event, divided by the bin width ⟹ dN/dpT

fig, ax = plt.subplots(figsize=(7, 5))
ax.hist(pT_initial, bins, weights=w, fc=(1, 0, 0, 0.35), ec="red", lw=1, label="initial")
ax.hist(pT_final, bins, weights=w, fc=(0, 0.6, 0, 0.35), ec="green", lw=1, label="final")
ax.set_xlabel(r"$p_T$ [GeV]")
ax.set_ylabel(r"$(1/N_{\rm events})\; dN/dp_T$ [GeV$^{-1}$]")
ax.legend()
fig.suptitle(info)
fig.tight_layout()
fig.savefig("HQs/HQ_Comparison/HQ_pT.png", dpi=200)
plt.close(fig)

# --- Data files: event-averaged distributions, (1/N_events) dN/dv for v = x, y, px, py, pT ---
# Columns: centre of the bin, initial, final.   Sum of a column × bin width = N_HQs
data = {"x":  (initial[:, 0], final[:, 0], np.linspace(-1.5, 1.5, 31), "fm"),
        "y":  (initial[:, 1], final[:, 1], np.linspace(-1.5, 1.5, 31), "fm"),
        "px": (initial[:, 4], final[:, 4], np.linspace(-10, 10, 41), "GeV"),
        "py": (initial[:, 5], final[:, 5], np.linspace(-10, 10, 41), "GeV"),
        "pT": (pT_initial, pT_final, np.arange(0, 10 + bin_width, bin_width), "GeV")}
for v, (v_ini, v_fin, bins, unit) in data.items():
    centres = 0.5 * (bins[1:] + bins[:-1])
    norm    = N_events * np.diff(bins)                          # divide by number of events and by bin width
    dN_ini  = np.histogram(v_ini, bins)[0] / norm
    dN_fin  = np.histogram(v_fin, bins)[0] / norm
    np.savetxt(f"HQs/HQ_Comparison/HQ_average_{v}.csv", np.column_stack((centres, dN_ini, dN_fin)),
               delimiter=",", comments="", fmt="%.6g",
               header=f"{v} [{unit}],initial (1/N_events) dN/d{v} [1/{unit}],final (1/N_events) dN/d{v} [1/{unit}]")

print(f"{N_events} events → 4 plots and 5 data files saved in HQs/HQ_Comparison/")
