# Hazard study, Version 3, 22 December 2026
- hazard_study.csv: 38 dangers with guard, how it was checked, a severity and likelihood score, and what is left; then 145 part faults
- sweep.cpp, sweep_results.csv: one fault at a time in every sensor, valve, pump, relay, bottle, calibration and own circuit board. Each fault is tried in 3 waters at 3 moments. 144 end safely. One is accepted: a wand leak that needs two faults. When the house water suddenly turns harder, the delivery under way only just stays inside the limits
- make_study.py: builds the list
"Safely" means: under 2 L too acidic, 2 L too strong or 2 L on the floor, no acid with pH up, no overfull tank, crop strength within 12% and settled pH 5.0 to 6.9.
New with the circuits of the own boards: the water stop, two separate watchdogs, the pump timer and the input guard (../electronics). A dead or frozen board ends safely in the simulation, and so do eight cases of two dosing pump plugs exchanged by mistake, the two scale plugs exchanged, and two level strips exchanged.
Every fault now also passes through the programs of our own boards, with their messages and delays. Twelve more faults break a board, its driver or its cable; all twelve end safely.
Limits: simulation and hand calculation only. Scores are engineering judgment. It is not a certified safety assessment. Two hidden faults at once are covered only by the 160 random pairs in controls/sim.
Run: g++ -std=c++11 -O2 -w -I../controls/core -I../controls/sim sweep.cpp -o sweep -pthread && ./sweep > sweep_results.csv; python3 make_study.py. One part only: ./sweep "Data line"
