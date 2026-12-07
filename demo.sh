#!/bin/bash
# Demo of Stress Buddy on benchmark case 06 (a real past submission).
# Run from the repository root:  bash demo.sh   (press Enter between parts)
clear
echo "My solution for Codeforces 2256A (got Wrong Answer):"
cat benchmark/06_range-triple/sol.cpp
read -r -p "" _
clear
python3 -m stressbuddy benchmark/06_range-triple/sol.cpp benchmark/06_range-triple/brute.cpp --gen triple --quiet $(cat benchmark/06_range-triple/run_args.txt)
read -r -p "" _
clear
head -14 benchmark/results.md
