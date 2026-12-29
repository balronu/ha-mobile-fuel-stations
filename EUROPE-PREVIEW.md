# Mobile Fuel Stations · Europa-Vorschau

Dieser Entwicklungszweig ergänzt eine optionale, manuell abrufbare Karte und einen gemeinsamen Abrufspeicher für öffentliche Landesdaten. Die drei bestehenden Karten und die Sensoren behalten ihren bisherigen Datenweg. Die Vorschau benötigt ein separat bereitgestelltes lokales Python-Modul `mobile_fuel_stations/europe` mit API-Version 1. Es ist im öffentlichen Branch nicht enthalten. Ohne das Modul meldet der neue Dialog beim Abruf einen fehlenden Datenbaustein.

```yaml
type: custom:mobile-fuel-europe
location: zone.home
grade: E10
radius: 15
providers:
  - de_tk
  - fr_dgccrf
  - fr_json
  - eu_wob
```

Als Standort sind auch Tracker oder Personen möglich. Je Karte sind B7, E5 oder E10 und 1 bis 25 km Luftlinie wählbar. Ohne Anbieterliste gilt die Standardauswahl des Datenmoduls. Der WebSocket-Aufruf ist für Administratoren vorgesehen. Er übermittelt keine GPS-Koordinaten an externe Dienste. Ein Landesabruf kann die Region erkennen lassen. Die Karte erzeugt keine neuen Sensoren und lädt beim Öffnen keine Preise automatisch.

## Schnittstelle

Der optionale Baustein liefert EuropeanMarket, einen Providerkatalog und die Übersetzung bestehender Tankerkönig-Ergebnisse. Er trennt Stationspreise und nationale Vergleichswerte. Der gemeinsame Speicher ist auf eine HA-Instanz begrenzt. Private, regionale und nur flüchtig darstellbare Anfragen nutzen eigene Abrufwege. Verbindungsdaten und Schlüssel gehören ausschließlich in die lokale Konfiguration.

Für die automatische rumänische Kreisauswahl ist eine lokal geprüfte GeoJSON-FeatureCollection unter `data/ro_counties.json` erforderlich. Jedes Polygon oder MultiPolygon benötigt den bestätigten Anbieterschlüssel in `properties.verified_slug`. Ohne diese Daten ist eine manuelle Angabe über `county` möglich. Keine automatische Ableitung aus Ortsnamen.

## Prüfung

`python -m unittest discover -s tests -p test_europe_pool.py` prüft Cachegrenzen und parallele Aufrufe. Vor einem Release stehen die Tests mit Home Assistant, Browser und den jeweiligen Anbietern aus.
