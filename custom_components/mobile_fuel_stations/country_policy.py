"""Select all markets touched by a search circle, independent of tracker country."""
from math import cos, radians

GRADES = {"diesel": "B7", "e10": "E10", "e5": "E5"}


def route(countries, settings):
    enabled = settings.get("provider_modes", ())
    result = set()
    if "DE" in countries and "tankerkoenig" in enabled and settings.get("tankerkoenig_api_key"):
        result.add("tankerkoenig")
    if ("AT" in countries and "petromap" in enabled and settings.get("petromap_api_key")
            and settings.get("petromap_privacy_accepted")):
        result.add("petromap")
    return result


def intersects(poly, lat, lon, km):
    dx = max(0.001, 111.2 * cos(radians(lat)))
    dy = 111.2
    west,south,east,north = poly["bbox"]
    if not (west-km/dx <= lon <= east+km/dx and south-km/dy <= lat <= north+km/dy):
        return False
    inside = False
    for ring in poly["rings"]:
        x,y = (ring[-1][0]-lon)*dx, (ring[-1][1]-lat)*dy
        for a,b in ring:
            u,v = (a-lon)*dx, (b-lat)*dy
            if (y > 0) != (v > 0) and x-y*(u-x)/(v-y) > 0:
                inside = not inside
            w,h = u-x,v-y
            frac = max(0,min(1,-(x*w+y*h)/(w*w+h*h or 1)))
            if (x+frac*w)**2+(y+frac*h)**2 <= km*km:
                return True
            x,y = u,v
    return inside


def markets(features, point, radius):
    return {f["iso"] for f in features
            if any(intersects(p, *point, radius) for p in f["polygons"])}
