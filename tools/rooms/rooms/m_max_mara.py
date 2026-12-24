import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import mall
ROOM, LOOKS, build = mall.get('max_mara')      # (what it looks like: garments/mall.py)
