# Mobile Fuel Stations

[Deutsch](README.md) · **English** · [v0.8.10 guide](https://github.com/balronu/ha-mobile-fuel-stations/blob/v0.8.10/README.en.md)

**Development version 1.0.0a7.** The current published release v0.8.10 retains its original provider selection. This guide describes the development branch.

Mobile Fuel Stations automatically checks which countries intersect the search circle around a tracker or fixed location. Near Saarbrücken this can include both German and French stations before crossing the border.

## NaKordoni

**NaKordoni is available again in the [development branch](https://github.com/balronu/ha-mobile-fuel-stations/tree/dev/europe-1.0).** The January 2027 pricing notice concerns Petromap. [NaKordoni Explorer](https://nakordoni.eu/en/developers/signup) offers limited, delayed data for approved markets.

In Mobile Fuel Stations options enter your personal API key and enable location sharing per vehicle. Earlier previews removed credentials. A previously removed key must be entered again. This version supports API keys only. Germany stays on Tankerkönig. Free matching station prices take priority per foreign country and fuel. NaKordoni fills gaps including outages, stale prices and closed stations. It is the primary source where no free feed exists. Country averages do not count as station quotes. After checking market access, the integration sends coordinates and radius up to once per key and fuel every 15 minutes, including near borders. Enabling NaKordoni bypasses Petromap. Keep the 2.1.3 combined card installed to see timestamped offers separately. No price data enters Recorder or forecasts. [Terms](https://nakordoni.eu/en/p/developer_api_terms).

## Setup

1. Back up your Home Assistant configuration. Use Marketplace or add [this repository](https://github.com/balronu/ha-mobile-fuel-stations) as a custom integration. The default installation uses the published release.
2. Under **Settings → Devices & services**, choose an entity with latitude and longitude for each vehicle or fixed location, such as `zone.home`.
3. Select diesel, E5 or E10, a 1–25 km straight-line radius, station slots and the automatic or manual mode. For moving vehicles enable movement updates.
4. Germany automatically uses [Tankerkönig](https://onboarding.tankerkoenig.de/) when a key is present. Leave the field blank in options to retain your key. Re-enter it if you previously disabled the connection.

## Data coverage

Germany uses Tankerkönig. France uses [public fuel reports](https://transport.data.gouv.fr/datasets/prix-des-carburants-en-france-flux-instantane-v2-amelioree). Spain uses [MITECO](https://energia.serviciosmin.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/EstacionesTerrestres/) with the export timestamp and limited E10 coverage. For Austria, enter a [Petromap v2 key](https://developer.petromap.eu/get-started) and explicitly allow location sharing for diesel and E5. Check pricing first. No subscription is created.

An optional matching SmartCamper profile can show additional data for Denmark, Italy, Slovenia and Romania in the Europe view. Product specificity varies. Romania requires a region. National reference prices stay separate from station prices. Unsupported areas can return no results.

### Other travel accounts

Apply for [MapaPump in Czechia](https://mapapump.cz/api-dokumentace) or [Fuel Finder in the UK](https://www.gov.uk/guidance/access-the-latest-fuel-prices-and-forecourt-data-via-api-or-email). The separate SmartCamper Fuel provider settings can store credentials. Live access is pending. No key is required for France or Spain.

## Dashboard

**Marketplace note** · If the development branch has migrated your profiles to configuration version 5, v0.8.10 cannot load them. Skip this older offer. If installed by mistake, reinstall the development branch and restart Home Assistant. Keep your existing profiles.

Replace the example entity with the overview sensor of your vehicle.

```yaml
type: custom:mobile-fuel-stations-card
entity: sensor.my_vehicle_nearby_stations
navigation: true
show_brand_logos: true
```

The optional admin preview requires a matching local profile.

```yaml
type: custom:mobile-fuel-europe
location: zone.home
grade: E10
radius: 15
```

### Combined SmartCamper card

For installations already running **both** Mobile Fuel Stations and SmartCamper Fuel 2.0.0, the [combined card](dashboard/smartcamper-fuel-combined.js) groups vehicle results, price history and the European comparison by fuel. The interface is German. A forecast without a recommendation to wait has no highlighted window. The separate SmartCamper backend is required and is not included in this download.

Copy the file to `/config/www/smartcamper-fuel-combined.js`. Change the existing SmartCamper module URL to `/local/smartcamper-fuel-combined.js?v=2.1.3`, then reload. Use only one resource for this card type. Save your old URL and card configuration for rollback.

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

Card 2.1.3 includes a visual editor for each fuel profile. Select its overview sensor. Replace both example sensor IDs. Mixed or uncertain opening states disable ranking badges. If all home stations are closed, the card lists their names when device mappings are available. The center label describes the forecast location. It does not configure tracking. Use top-level `only: diesel` and `dark: true` for the motorhome. Optional `level_entity` (%) and `range_entity` (km) feed the E10 reserve warning. Use `fixed` for an existing Tankerkönig card configuration.

## Privacy and troubleshooting

Country selection runs locally. Configured German and Austrian position-based providers receive coordinates and a radius. The French and Spanish national exports do not receive vehicle coordinates. Home Assistant attributes may contain location data. GPS age, movement thresholds and cooldowns can delay results. Check `countries`, `active_sources` and `last_update_result`. Distance is straight-line and does not establish motorhome access.

## Migration

Overview and station slot IDs are retained. The three account sensors per former NaKordoni profile disappear. Review custom automations and dashboards. For rollback restore the matching configuration backup and previous component version together.

