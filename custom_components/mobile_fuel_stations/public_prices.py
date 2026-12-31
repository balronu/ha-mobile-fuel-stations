"""Anonymous country exports. No device coordinates or API key leave HA."""
import asyncio
import io
import json
from datetime import datetime
from math import asin, cos, radians, sin, sqrt
from time import time
from xml.etree import ElementTree
from zipfile import ZipFile
from zoneinfo import ZoneInfo
from .providers.base import Station

FEEDS = {
    "FR": ("fr_dgccrf","https://donnees.roulez-eco.fr/opendata/instantane_ruptures",1200),
    "ES": ("es_miteco","https://energia.serviciosmin.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/EstacionesTerrestres/",3600),
}


def french(raw):
    with ZipFile(io.BytesIO(raw)) as archive:
        files = [f for f in archive.infolist() if f.filename.lower().endswith(".xml")]
        if len(files) != 1 or files[0].file_size > 100_000_000:
            raise ValueError("Invalid national archive")
        content = archive.read(files[0])
    if b"<!DOCTYPE" in content.upper():
        raise ValueError("Unexpected document type")
    for shop in ElementTree.fromstring(content).findall("pdv"):
        if shop.find("fermeture") is not None:
            continue
        unavailable = {x.get("nom") for x in shop.findall("rupture")}
        for price in shop.findall("prix"):
            name = price.get("nom")
            fuel = {"Gazole":"diesel","E10":"e10","SP95":"e5"}.get(name)
            if not fuel or name in unavailable:
                continue
            try:
                when = datetime.fromisoformat(price.attrib["maj"])
                if not when.tzinfo:
                    when = when.replace(tzinfo=ZoneInfo("Europe/Paris"))
                yield (shop.attrib["id"],shop.findtext("adresse") or shop.attrib["id"],
                       shop.findtext("ville") or "", float(shop.attrib["latitude"])/100000,
                       float(shop.attrib["longitude"])/100000, fuel, float(price.attrib["valeur"]), when)
            except (KeyError,ValueError,TypeError):
                continue


def spanish(raw):
    body = json.loads(raw)
    published = datetime.strptime(body["Fecha"],"%d/%m/%Y %H:%M:%S").replace(tzinfo=ZoneInfo("Europe/Madrid"))
    for shop in body["ListaEESSPrecio"]:
        for fuel,field in (("diesel","Gasoleo A"),("e10","Gasolina 95 E10"),("e5","Gasolina 95 E5")):
            try:
                if fuel == "diesel" and float(str(shop.get("% Éster metílico") or "0").replace(",",".")) > 7:
                    continue
                yield (str(shop["IDEESS"]),shop.get("Rótulo") or shop["Dirección"],
                       shop.get("Localidad",""),float(shop["Latitud"].replace(",",".")),
                       float(shop["Longitud (WGS84)"].replace(",",".")),fuel,
                       float(shop["Precio "+field].replace(",",".")),published)
            except (KeyError,ValueError,TypeError,AttributeError):
                continue


def nearby(rows, country, point, radius, fuels, now):
    lat,lon = point
    result = []
    for sid,name,place,y,x,fuel,value,when in rows:
        if not sid or fuel not in fuels or not 0 < value < 100 or not -90 <= y <= 90 or not -180 <= x <= 180:
            continue
        if abs(y-lat)>radius/110 or not -120 <= now-when.timestamp() <= (259200 if country=="FR" else 10800):
            continue
        a = sin(radians(y-lat)/2)**2 + cos(radians(lat))*cos(radians(y))*sin(radians(x-lon)/2)**2
        km = 12742*asin(sqrt(min(1,a)))
        if km <= radius:
            result.append(Station(sid,name,"",value,km,None,"","","",place,y,x,
                                  currency="EUR",price_updated_at=when,country_code=country,
                                  provider=FEEDS[country][0],fuel_type=fuel,requested_fuel=fuel))
    return result


async def national(owner, country, point, radius):
    pid,url,interval = FEEDS[country]
    state = owner.hass.data.setdefault("mobile_fuel_stations.bulk",{}).setdefault(
        country, {"lock":asyncio.Lock(),"due":0,"rows":()})
    async with state["lock"]:
        if time() >= state["due"]:
            state.update(due=time()+300,rows=(),status="unavailable")
            async with owner.session.get(url,timeout=30,allow_redirects=False) as response:
                if response.status != 200:
                    owner.sources[pid] = "unavailable"
                    return []
                raw = bytearray()
                async for chunk in response.content.iter_chunked(65536):
                    raw.extend(chunk)
                    if len(raw)>32000000:
                        raise ValueError("Oversized feed")
            parser = french if country=="FR" else spanish
            rows = await owner.hass.async_add_executor_job(lambda:tuple(parser(bytes(raw))))
            state.update(due=time()+interval,rows=rows,status="ok" if rows else "empty")
        owner.sources[pid] = state["status"]
        return await owner.hass.async_add_executor_job(
            nearby,state["rows"],country,point,radius,owner.fuel_types,time())
