"""MuJoCo models of the MÖBIUS benchmark's objects and task plates.

Each model is a folder with a meta.yaml, in the Personal Robotics Lab's asset_manager format:

    >>> from asset_manager import AssetManager
    >>> from mobius_assets import CATALOG_DIR
    >>> assets = AssetManager(CATALOG_DIR)
    >>> assets.by_category("peg")
    ['hexagon-peg', 'rectangle-peg', 'round-peg']
    >>> assets.get_path("round-peg", "mujoco")          # a path for mujoco.MjModel.from_xml_path
"""
from pathlib import Path

__version__ = "0.1.0"

_here = Path(__file__).resolve().parent
# A wheel carries its own copy of the catalog. A checkout uses the repository's.
CATALOG_DIR = _here / "catalog" if (_here / "catalog").is_dir() else _here.parents[1] / "catalog"
OBJECTS_DIR = CATALOG_DIR / "objects"
PLATES_DIR = CATALOG_DIR / "plates"
