# Hazard study, Version 3, 22 December 2026
- hazard_study.csv: 31 dangers with guard, how it was checked, a severity and likelihood score, and what is left; then 117 part faults
- sweep.cpp, sweep_results.csv: one fault at a time in every sensor, valve, pump, relay, bottle and calibration. Each fault is tried in 3 waters at 3 moments. 115 end safely. Two are accepted: a wand leak that needs two faults, and one delivery under way when the house water changes suddenly
- make_study.py: builds the list
"Safely" means: under 2 L too acidic, 2 L too strong or 2 L on the floor, no acid with pH up, no overfull tank, crop strength within 12% and settled pH 5.0 to 6.9.
Limits: simulation and hand calculation only. Scores are engineering judgment. It is not a certified safety assessment. Two hidden faults at once are covered only by the 160 random pairs in controls/sim.
Run: g++ -std=c++11 -O2 -w -I../controls/core -I../controls/sim sweep.cpp -o sweep -pthread && ./sweep > sweep_results.csv; python3 make_study.py
