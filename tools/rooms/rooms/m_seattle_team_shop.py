import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from garments import mall
ROOM, LOOKS, build = mall.get('seattle_team_shop')      # (what it looks like: garments/mall.py)
