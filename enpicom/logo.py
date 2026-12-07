# %%

import cadquery as cq
import ocp_vscode as ov

size = 89

sphere_radius = size * 0.075
rod_radius = sphere_radius * 0.25

layers = {
    "top": cq.Workplane("XY")
    .workplane(offset=size / 2.5)
    .polygon(3, size * 0.5),
    "hex": cq.Workplane("XY").polygon(6, size),
    "bottom": cq.Workplane("XY")
    .workplane(offset=-size / 2.5)
    .polygon(3, size * 0.5),
}

TRI = {"a": "<X and <Y", "b": "<X and >Y", "c": ">X"}
HEX = {
    "w": "<X",
    "e": ">X",
    "sw": "<(1,1,0)",
    "nw": "<(1,-1,0)",
    "ne": ">(1,1,0)",
    "se": ">(1,-1,0)",
}

# Which triangle vertices connect to which hexagon vertices (same for top and bottom)
TRI_TO_HEX = [
    ("a", "sw"),
    ("a", "w"),
    ("a", "se"),
    ("b", "w"),
    ("b", "nw"),
    ("b", "ne"),
    ("c", "e"),
    ("c", "ne"),
    ("c", "se"),
]
TRI_EDGES = [("a", "b"), ("a", "c"), ("b", "c")]
HEX_EDGES = [
    ("w", "nw"),
    ("w", "sw"),
    ("sw", "se"),
    ("se", "e"),
    ("e", "ne"),
    ("ne", "nw"),
]


def point(layer: str, selector: str) -> cq.Vector:
    vertex = layers[layer].vertices(selector).val()
    assert isinstance(vertex, cq.Vertex)
    return vertex.Center()


def rod(a: cq.Vector, b: cq.Vector) -> cq.Solid:
    return cq.Solid.makeCylinder(rod_radius, (b - a).Length, a, b - a)


edges = (
    [(point("top", TRI[i]), point("top", TRI[j])) for i, j in TRI_EDGES]
    + [(point("bottom", TRI[i]), point("bottom", TRI[j])) for i, j in TRI_EDGES]
    + [(point("hex", HEX[i]), point("hex", HEX[j])) for i, j in HEX_EDGES]
    + [
        (point(tri, TRI[t]), point("hex", HEX[h]))
        for tri in ("top", "bottom")
        for t, h in TRI_TO_HEX
    ]
)

logo = cq.Workplane("XY")
for layer in layers.values():
    logo = logo.union(layer.vertices().sphere(sphere_radius))
for a, b in edges:
    logo = logo.union(cq.Workplane("XY").add(rod(a, b)))

ov.show(logo)

# %%

logo.export("enpicom_3d.stl")

# %%
