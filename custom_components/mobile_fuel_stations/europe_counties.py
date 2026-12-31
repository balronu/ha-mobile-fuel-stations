"""Optional RO boundary index. Never guess a provider slug from a place name."""

import json
from pathlib import Path
import re


class Counties:
    def __init__(self, path=None):
        path = path or Path(__file__).with_name("data") / "ro_counties.json"
        self.polygons = []
        if not path.is_file():
            return
        from .europe.geography import Polygon, coordinates
        payload = json.loads(path.read_text(encoding="utf-8"))
        for item in payload["features"]:
            slug = item["properties"]["verified_slug"]
            if not re.fullmatch(r"[a-z0-9-]{1,40}", slug):
                raise ValueError("Invalid county slug")
            shape = item["geometry"]
            if shape["type"] not in ("Polygon", "MultiPolygon"):
                raise ValueError("Invalid geometry")
            polygons = shape["coordinates"]
            if shape["type"] == "Polygon":
                polygons = [polygons]
            for rings in polygons:
                points = [p for ring in rings for p in ring]
                if not rings or any(len(r) < 4 or r[0] != r[-1] for r in rings):
                    raise ValueError("Invalid ring")
                if any(coordinates(y, x) is None for x,y in points):
                    raise ValueError("Invalid coordinates")
                xs, ys = zip(*points)
                self.polygons.append(Polygon(slug,(min(xs), min(ys), max(xs), max(ys)),rings))

    def search(self, point, radius):
        return sorted({shape.country for shape in self.polygons
                       if shape.distance_km(point, radius + .3) <= radius + .3})
