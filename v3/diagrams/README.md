# Plumbing and wiring diagrams, Version 3, 22 December 2026
- NDM-V3_plumbing_and_wiring.pdf: all four sheets. The same sheets as .svg and .png
  1 plumbing, 2 power and safety, 3 controller connections, 4 crop-zone kit
- netlist.py: every tube, power branch and signal as data. draw.py draws the sheets from it and writes tube_list.csv, wire_list.csv and signal_list.csv
- check.py: 38 rules on that data, results in check_results.txt. Example: every path to a crop passes the outlet check and two valves; every signal in the code has one terminal
Run: python3 check.py; python3 draw.py; python3 make_pdf.py
Not certified. Fuse and wire sizes are first choices from calculated loads. A qualified person must review them. The circuits of the own boards are in electronics/; their check (check_boards.py) reads these lists too.
