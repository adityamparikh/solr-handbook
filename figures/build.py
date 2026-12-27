"""Render every figure:  python3 figures/build.py [name ...]"""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kit  # noqa: E402

for mod in sorted(Path(__file__).parent.glob("ch*.py")):
    importlib.import_module(mod.stem)
sys.exit(1 if kit.render(set(sys.argv[1:])) else 0)
