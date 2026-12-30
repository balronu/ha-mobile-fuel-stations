# Mobile Fuel Stations

**Deutsch** · [English](README.en.md) · [Anleitung zu v0.8.10](https://github.com/balronu/ha-mobile-fuel-stations/blob/v0.8.10/README.md)

Mobile Fuel Stations sucht rund um ein Fahrzeug oder einen festen Standort nach Tankstellen. Du stellst den Suchradius einmal ein. Die Integration bestimmt bei jeder Suche lokal, welche Länder der Kreis berührt. Bei Saarbrücken können dadurch schon vor dem Grenzübertritt deutsche und französische Angebote erscheinen.

**Entwicklungsversion 1.0.0a5.** Die letzte veröffentlichte Version v0.8.10 hat noch die bisherige Anbieterwahl. Die Hinweise unten gelten für den Entwicklungszweig.

## Warum NaKordoni entfällt

Für die geplante Nutzung auf Reisen wäre ein kostenpflichtiger NaKordoni-Zugang nötig. Deshalb entfällt dieser Anbieter. Beim bisherigen Zugang hing die Abdeckung von den für das jeweilige Konto freigegebenen Märkten und dem verfügbaren Abrufkontingent ab. Für zwei bewegliche Fahrzeuge waren darum eine zusätzliche Anmeldung, Berechtigungsprüfungen und eine eigene Quotenverwaltung nötig. Wir bevorzugen eine automatische Suche über länderspezifische Quellen. Die Änderung ist eine Projektentscheidung. Die Preisänderung bei Petromap ist ein separates Thema.

NaKordoni entfällt einschließlich API-Key-Feld, OAuth-Anmeldung, Ersatzabruf, Prüfaktion und Kontosensoren. Beim Wechsel auf das neue Konfigurationsschema entfernt die Migration die zugehörigen lokalen Anmeldedaten aus den Mobile-Fuel-Stations-Einträgen. Das externe Konto bleibt bestehen. Wer bisher ausschließlich diese Quelle nutzte, benötigt für deutsche Preise einen eigenen Tankerkönig-Schlüssel. In manchen Ländern entfallen bisherige Stationsangebote.

## Einrichtung

1. Sichere die Home-Assistant-Konfiguration. Installiere Mobile Fuel Stations über den Marketplace oder füge [das Repository](https://github.com/balronu/ha-mobile-fuel-stations) als benutzerdefinierte Integration hinzu. Die normale Versionsauswahl installiert den veröffentlichten Stand.
2. Richte unter **Einstellungen → Geräte & Dienste** ein Profil je Fahrzeug oder Standort ein. Die Entität muss Breiten- und Längengrad liefern. Für einen festen Standort eignet sich `zone.home`.
3. Wähle Diesel, E5 oder E10, den Radius von 1 bis 25 km Luftlinie und die Anzahl der angezeigten Stationen. Wähle für eine mitfahrende Suche den automatischen Modus mit Bewegungsaktualisierung.
4. Für Deutschland wird mit hinterlegtem Schlüssel automatisch [Tankerkönig](https://onboarding.tankerkoenig.de/) genutzt. Ein leeres Feld in den Optionen behält den Schlüssel bei. Hast du den Zugang früher deaktiviert, gib den Schlüssel zur Aktivierung erneut ein.

## Abdeckung

| Gebiet | Stationen und Grenzen |
| --- | --- |
| Deutschland | Tankerkönig für Diesel, E5 und E10. Ein Abruf fasst die Sorten zusammen. |
| Frankreich | [Amtliche Stationsmeldungen](https://transport.data.gouv.fr/datasets/prix-des-carburants-en-france-flux-instantane-v2-amelioree). Ausfälle, Betriebsschließungen und alte Meldungen werden berücksichtigt. |
| Spanien | [MITECO](https://energia.serviciosmin.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/EstacionesTerrestres/). E10 ist regional selten. Zeitstempel des Exports. |
| Österreich | [Petromap v2](https://developer.petromap.eu/get-started) für Diesel und E5. Optionaler Schlüssel und separate Standortfreigabe erforderlich. Tarif prüfen. |
| Dänemark, Italien, Slowenien, Rumänien | Zusätzliche Daten sind vom optionalen SmartCamper-Profil abhängig. Die Europa-Ansicht unterscheidet generische Sorten und exakte Produkte. Rumänien benötigt eine Region. |

Die eigenständige Integration hat keine flächendeckenden europäischen Stationspreise. Landeswerte aus einem zusätzlich installierten SmartCamper-Profil bleiben getrennt. Sie werden keiner bestimmten Tankstelle zugeordnet. Die optionalen Profilwerte erfordern einen passenden Standort, Radius und Kraftstoff. Ohne nutzbare Quelle bleibt die Stationsanzeige leer oder nicht verfügbar.

### Weitere Reisezugänge

[MapaPump für Tschechien](https://mapapump.cz/api-dokumentace) und [Fuel Finder für das Vereinigte Königreich](https://www.gov.uk/guidance/access-the-latest-fuel-prices-and-forecourt-data-via-api-or-email) lassen sich beim jeweiligen Anbieter beantragen. Der separate SmartCamper Tankassistent kann die Zugangsdaten unter Anbieter speichern. Der Live-Abruf ist noch nicht freigegeben. Frankreich und Spanien benötigen keinen API-Key.

## Dashboard

**Hinweis zum Marketplace** · Wenn der Entwicklungszweig bereits Konfiguration 5 verwendet, kann v0.8.10 die Fahrzeugprofile nicht laden. Überspringe dieses ältere Angebot. Bei einem versehentlichen Wechsel installiere den Zweig erneut und starte Home Assistant neu. Die Profile können erhalten bleiben.

Ersetze die Beispiel-ID durch den Übersichtssensor des gewünschten Fahrzeugs.

```yaml
type: custom:mobile-fuel-stations-card
entity: sensor.mein_fahrzeug_nearby_stations
navigation: true
show_brand_logos: true
```

Die Europa-Vorschau für Administratoren ist optional und benötigt für den Datenabruf ein passendes lokales Profil.

```yaml
type: custom:mobile-fuel-europe
location: zone.home
grade: E10
radius: 15
```

### Gemeinsame Karte mit SmartCamper

Wer bereits SmartCamper Fuel 2.0.0 und Mobile Fuel Stations betreibt, kann die [kombinierte Karte](dashboard/smartcamper-fuel-combined.js) verwenden. Sie zeigt die Prognose mit Verlauf, die aufklappbare Fahrzeugliste und den Europa-Vergleich je Kraftstoff. Eine Schätzung ohne Warteempfehlung bekommt kein hervorgehobenes Tankfenster. Beide Integrationen bleiben erforderlich. Die Karte verschiebt keine Lerndaten und startet keine eigene Hintergrundsuche.

Kopiere die Datei nach `/config/www/smartcamper-fuel-combined.js`. Ändere die **bestehende** SmartCamper-Kartenressource auf `/local/smartcamper-fuel-combined.js?v=2.1.2` (JavaScript-Modul). Lade die Oberfläche neu. Beide Dateien registrieren denselben Kartentyp, lade deshalb nur eine. Die Kartenversion ist unabhängig von der Integrationsversion. Der SmartCamper-Serverteil ist separat installiert und in diesem Download nicht enthalten.

```yaml
type: custom:smartcamper-fuel-card
diesel:
  vehicle: Wohnmobil
  center: Fahrzeugstandort
  nearby:
    type: custom:mobile-fuel-stations-card
    entity: sensor.mein_wohnmobil_nearby_stations
    navigation: true
e10:
  vehicle: Pkw
  center: Heimatstandort
  nearby:
    type: custom:mobile-fuel-stations-card
    entity: sensor.mein_pkw_nearby_stations
    navigation: true
```

Ab Karte 2.1.2 kannst du die Fahrzeuglisten im visuellen Editor konfigurieren. Öffne den jeweiligen Kraftstoff und wähle den Übersichtssensor. Ersetze beide Beispiel-IDs. Bei gemischtem oder unbestätigtem Öffnungsstatus verwendet die Karte eine Liste ohne Rangabzeichen. Sind alle Heimatstationen geschlossen, zeigt sie bei verfügbarer Gerätezuordnung deren Namen. `center` beschriftet das Prognosegebiet. Die tatsächliche Position ergibt sich aus der jeweiligen Integration. `only: diesel` und `dark: true` auf oberster Ebene eignen sich für das Wohnmobil. Optional nehmen `level_entity` und `range_entity` die E10-Fahrzeugsensoren in % und km auf. Unter `fixed` lässt sich die Konfiguration einer installierten `custom:tankerkoenig-card` einfügen. Sichere die bisherigen Karten vor dem Ersetzen. Zur Rückkehr die alte Ressourcen-URL und Kartenkonfiguration wiederherstellen.

## Aktualisierung und Datenschutz

Die Standortprüfung läuft lokal. Deutsche Umkreisanfragen senden bei aktivem Zugang Koordinaten und Radius an Tankerkönig. Ein ausdrücklich konfigurierter österreichischer Zugang kann ebenfalls Positionsdaten übertragen. Die öffentlichen französischen und spanischen Exporte werden ohne Fahrzeugkoordinaten abgerufen. Der Standort kann in den Attributen von Home Assistant stehen.

Bewegungsschwelle, Abrufintervall und Wartezeiten können die Anzeige nach einem Grenzübertritt verzögern. Prüfe bei fehlenden Treffern zuerst den GPS-Zeitstempel sowie die Attribute `countries`, `active_sources` und `last_update_result`. Die Luftlinie ist keine Fahrstrecke. Die Navigation bestätigt keine Wohnmobilzufahrt.

## Migration und Rückfall

Die Kennungen der Übersicht und der Stationsplätze bleiben erhalten. Die drei Kontosensoren pro bisherigem NaKordoni-Profil entfallen. Entferne Verweise auf diese Sensoren aus eigenen Karten und Automationen. Für eine vollständige Rückkehr zur vorherigen Version sind die passende Konfigurationssicherung und die alte Komponentenversion erforderlich. Die Migration stellt entfernte Zugangsdaten bei einem Downgrade nicht wieder her.

### Kompatibilität mit SmartCamper 2.0.0

Beim gemeinsamen Start entfernt Mobile Fuel Stations den ungenutzten NaKordoni-Platzhalter aus dem laufenden Formular und der Diagnoseliste des alten Tankassistenten. Seine Dateien und gespeicherten Einstellungen bleiben unverändert. Läuft der alte Tankassistent allein, kann sein ursprüngliches Feld wieder erscheinen.
