"""A design keeps its fingerprint when the same shape is saved again, and loses it when the shape changes."""
import sys
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from check_plate import fingerprint  # noqa: E402

PEG = ROOT / "catalog" / "objects" / "hexagon-peg" / "object.step"


def test_a_saved_copy_keeps_the_fingerprint(tmp_path):
    peg = cq.importers.importStep(str(PEG))
    cq.exporters.export(peg, str(tmp_path / "copy.step"))
    cq.exporters.export(peg.faces(">Z").chamfer(0.5), str(tmp_path / "changed.step"))
    assert (tmp_path / "copy.step").read_bytes() != PEG.read_bytes() and fingerprint(tmp_path / "copy.step") == fingerprint(PEG)
    assert fingerprint(tmp_path / "changed.step") != fingerprint(PEG)
