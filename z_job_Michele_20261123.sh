#!/bin/bash
# =========================================================================================================================================== #
#  Job script for Michele's code, the SAME file on all my machines.          Updated by Pooja (30.12.2026)
#  Run it from inside the code folder:        bash z_job_Michele_20261123.sh
#
#  It tries the Python of each line below, from top to bottom, and uses the first one that exists on this machine.
#  New machine: add one line with the full path of its Python.
# =========================================================================================================================================== #
PYTHON_LIST="
/home/pooja4593/Downloads/Softwares/miniconda3/envs/condacurraun/bin/python
/home/Pooja/z_Softwares/miniconda3/envs/condacurraun/bin/python
/home/pooja/z_Softwares/miniconda3/envs/condacurraun/bin/python
/nashome5/poojapo/miniconda3/envs/condacurraun/bin/python
/n/work/poojapo/z_Softwares/miniconda3/envs/Glasma_Environment/bin/python
/n/work00/poojapo/z_Softwares/miniconda3/envs/condacurraun/bin/python
"
# Order of the lines:  1) My Ubuntu office laptop    2) IIT Goa: Physics    3) IIT Goa: SKD
#                      4) JYU: Kone                  5) JYU: flatb          6) JYU: Thingfish, Tarandot, Calaf

PYTHON=""
for p in $PYTHON_LIST; do
    if [ -x "$p" ]; then PYTHON="$p"; break; fi
done
if [ -z "$PYTHON" ]; then
    echo "Job NOT started: no Python of the list was found on $(hostname -s). Add its path to PYTHON_LIST."
    exit 1
fi
echo "Machine: $(hostname -s)      Python: $PYTHON"


# ------------------------------------------------------------- Check the packages ------------------------------------------------------------- #
if ! "$PYTHON" -c "import joblib, numpy, scipy, pandas, matplotlib"; then
    echo "Job NOT started: a package is missing (see the error above). Install it with:   $PYTHON -m pip install <package>"
    exit 1
fi


# -------------------------------------------------------------- Limit the threads -------------------------------------------------------------- #
# The events run in parallel (one core per event, see MASTER_CODE.py). Each event must use only 1 thread,
# otherwise every event starts one thread per core and the machine is overloaded.
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export NUMBA_NUM_THREADS=1


# --------------------------------------------------------------------- Run --------------------------------------------------------------------- #
# Launch in background, output and errors go to nohup.out.   -u = write the output immediately
nohup "$PYTHON" -u MASTER_CODE.py >> nohup.out 2>&1 &

# Capture process ID
PID=$!
echo $PID > z_jobfileID.pid

echo "================================================="
echo "Michele code script running in background with PID: $PID"
echo "Log file: nohup.out"
echo "Track output live with: tail -f nohup.out"
echo "================================================="
