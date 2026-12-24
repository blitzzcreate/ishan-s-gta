# Macy's, level 2: as level 1 (m_macys.py), with clothes from the entrance on.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m_macys
from m_macys import LOOKS
ROOM = dict(m_macys.ROOM, h=4.00, seed=402, front=dict(m_macys.ROOM['front'], head=3.2))


def build(K): m_macys.build(K, first=False)
