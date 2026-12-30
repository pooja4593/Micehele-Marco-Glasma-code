# ==============================================================================================
# Added by Pooja (30.12.2026): parameters written above my plots, all taken from glasma_config.py
#
# Used by compare_HQ_Initial_Final.py, plot_energy_density.py and average_HQ_rows.py:
# a change here changes the labels of all these plots.
# NOTE: the values are those in glasma_config.py NOW. If a plot script is run by hand on an old output folder,
#       glasma_config.py must have the same values as in that run, otherwise the labels are wrong.
# ==============================================================================================
import glasma_config as cfg

hbarc    = 0.1973269804                                     # [GeV·fm]
tau_form = hbarc / (2 * cfg.mass_HQ)                        # formation time of the HQs, 1/(2m)   [fm]

# Lattice: L_T, L_η = size of the box in the transverse plane and along the space-time rapidity η;  N_T, N_η = number of points;  N_sheets = number of colour sheets
LATTICE = rf"$L_T = {cfg.Lx:g}$ fm,  $L_\eta = {cfg.Leta:g}$,  $N_T = {cfg.Nx}$,  $N_\eta = {cfg.N_eta}$,  $N_{{\rm sheets}} = {cfg.Nsheets}$"
# Last two lines: model of each of the two nuclei (p = projectile 1, A = projectile 2), from i_homogen_p and i_homogen_A:
#     0 = hotspots: μ follows the thickness function T_p of the N_part nucleons  ⟹  write N_part (μ_A of the config is not used)
#     1 = wall: uniform μ                                                        ⟹  write μ      (N_part has no effect on the fields)
#     2 = Gaussian tube: μ is a Gaussian in the transverse plane, centred at 0   ⟹  write its maximum μ
# In the code, the value of μ for 1 and 2 is mu_A for BOTH nuclei.
def nucleus(name, i_homogen, Npart):
    setting = f"i_homogen_{name} = {i_homogen}"                 # shown in brackets, as written in glasma_config.py
    if i_homogen == 1:
        return rf"{name}: wall ({setting}), $\mu_{name} = {cfg.mu_A:g}$ GeV"
    if i_homogen == 2:
        return rf"{name}: Gaussian tube ({setting}), $\mu_{name}^{{\rm max}} = {cfg.mu_A:g}$ GeV"
    return rf"{name}: hotspots ({setting}), $N_{{\rm part}}^{{\,{name}}} = {Npart}$"

NUCLEI = nucleus("p", cfg.i_homogen_p, cfg.Npart_p) + "\n" + nucleus("A", cfg.i_homogen_A, cfg.Npart_A)

# Times: τ_i = initial glasma time (tau_start),  τ_form = HQs start to evolve,  τ_f = final glasma time (tf).   The two nuclei are written below the times
TIMES_GLASMA = rf"$\tau_i = {cfg.tau_start:g}$ fm,  $\tau_f = {cfg.tf:g}$ fm" + "\n" + NUCLEI
TIMES        = rf"$\tau_i = {cfg.tau_start:g}$ fm,  $\tau_{{\rm form}} = {tau_form:.3f}$ fm,  $\tau_f = {cfg.tf:g}$ fm" + "\n" + NUCLEI

# Heavy-quark flavour: "charm" or "beauty"
FLAVOR = cfg.hq_flavor.lower()
