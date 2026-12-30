#!/bin/zsh
# plan, placement, validation and Blender scene of SKBG:  zsh bucaramanga/tools/build.sh [options of apt.py build]
cd "$(dirname "$0")/../.." && python3 bucaramanga/tools/plan.py airport-scenery/scripts bucaramanga/airport.json && python3 bucaramanga/tools/place.py airport-scenery/scripts bucaramanga/airport.json &&
python3 airport-scenery/scripts/apt.py validate bucaramanga | grep -v TODO && python3 airport-scenery/scripts/apt.py build bucaramanga "$@" 2>&1 | grep -v "cameras:" | cut -c1-230
