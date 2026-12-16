"""Iš CalculiX FRD sukuria FreeCAD dokumentus su vietiniais FEM rezultatais."""
import FreeCAD as App
import ObjectsFem
import Part
from feminout import importCcxFrdResults

from pathlib import Path
import sys


def add_deformed_lines(doc, analysis, result, factor):
    mesh = result.Mesh.FemMesh
    displacements = dict(zip(result.NodeNumbers, result.DisplacementVectors))
    wires = []
    for edge in mesh.Edges:
        start, end, middle = mesh.getElementNodes(edge)
        positions = [mesh.getNodeById(node) + factor*displacements[node]
                     for node in (start, middle, end)]
        wires.append(Part.makePolygon(positions))
    obj = doc.addObject("Part::Feature", "DeformuotosAsys")
    obj.Label = f"Apskaičiuotos deformuotos ašys ×{factor}"
    obj.Shape = Part.makeCompound(wires)
    analysis.addObject(obj)


def export(root):
    for name, title in (("tolygus", "Tolygus sniegas"), ("sankaupa", "Sankaupa prie namo")):
        doc = App.newDocument(f"Stogine_{name}")
        doc.Label = "Stoginė — " + title
        analysis = ObjectsFem.makeAnalysis(doc)
        result = importCcxFrdResults.importFrd(str(root / f"{name}.frd"), analysis=analysis)
        if result is None or not result.DisplacementVectors or not result.Mesh.FemMesh.EdgeCount:
            raise ValueError(f"Nepavyko importuoti CalculiX rezultato: {name}")
        result.Label = "CalculiX · G + S poslinkiai (mm)"
        add_deformed_lines(doc, analysis, result, 20)
        doc.recompute()
        doc.saveAs(str(root / f"Stogine-{name}.FCStd"))
        print(f"{title}: {result.Mesh.FemMesh.NodeCount} mazgų, "
              f"{max(result.DisplacementLengths):.3f} mm didžiausias poslinkis")
        App.closeDocument(doc.Name)


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "CalculiX"
    export(root.resolve())
