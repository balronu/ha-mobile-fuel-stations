# Changelog

## [1.0.0] - 2026-12-31

### Deutsch

- Die Umkreissuche berücksichtigt alle Länder im Suchradius. Deutschland verwendet automatisch Tankerkönig mit API-Key. Frankreich und Spanien liefern freie Stationspreise.
- Im Ausland haben passende freie Angebote je Land und Sorte Vorrang. NaKordoni ergänzt Lücken und versorgt freigeschaltete Märkte ohne freie Quelle. Dafür sind API-Key und Standortfreigabe je Profil erforderlich. Verzögerte Reiseangebote erscheinen separat in der optionalen kombinierten Karte 2.1.3. Der SmartCamper-Server ist separat erforderlich.
- **Vor dem Update Home Assistant sichern.** Profilversion 5 erhält Übersicht und Stationsplätze. Die bisherigen NaKordoni-Kontosensoren und OAuth entfallen. Schlüssel und Freigaben nach dem Neustart prüfen. Für die Rückkehr zu 0.8.x die passende Sicherung wiederherstellen.

### English

- Radius searches include countries across nearby borders. Germany automatically uses Tankerkönig with a key. France and Spain have public station feeds.
- Abroad, free station offers take priority per country and fuel. NaKordoni covers gaps and markets without free feeds, subject to account access, an API key and location consent per profile. Delayed offers appear separately on the optional combined card 2.1.3 with a separate SmartCamper backend.
- **Back up Home Assistant before updating.** Configuration version 5 keeps overview and station slots. Legacy NaKordoni account sensors and OAuth are removed. Check keys and consent after restart. Restore a matching backup to roll back to 0.8.x.

## [0.8.9] - 2026-11-21

### Deutsch

- Schützt automatische Nakordoni-Fuel-Abfragen bei GPS-Rauschen und Stillstand:
  erfolgreiche Ergebnisse werden unterhalb von 3 km bis zu 24 Stunden aus dem
  Cache verwendet.
- Berücksichtigt die aktuelle Nakordoni-`fuel`-Tagesquote, Reset-Zeitpunkte und
  Quota-Header; bekannte erschöpfte Kontingente blockieren weitere automatische
  Abrufe ohne Retry-Schleife.
- Prüft Mehrfachkraftstoff-Zyklen vorab und dedupliziert `/account/usage` über
  Config Entries mit demselben Zugang, ohne Credentials oder private
  Koordinaten zu diagnostizieren.
- Ergänzt Regressionen für GPS-Events, Neustart-/Cache-Grenzen, E5/E10,
  gemeinsame Zugänge, Quota-Erschöpfung und manuelle Abrufe.

### English

- Protects automatic Nakordoni fuel requests from GPS noise and stationary
  polling by reusing successful results below 3 km for up to 24 hours.
- Uses Nakordoni's current `fuel` daily quota, reset times, and quota headers;
  known exhausted budgets block further automatic requests without retry loops.
- Pre-checks multi-fuel cycles and deduplicates `/account/usage` across Config
  Entries sharing a credential without exposing credentials or private
  coordinates in diagnostics.
- Adds regressions for GPS events, restart/cache boundaries, E5/E10, shared
  credentials, quota exhaustion, and manual refreshes.

## [0.8.8] - 2026-11-09

### Deutsch

- Die Erstkonfiguration zeigt die Sortierkraftstoff-Auswahl in einem eigenen
  Schritt und bietet ausschließlich die zuvor gewählten Kraftstoffe an.
- E5-, Diesel- und Mehrfachauswahl korrigieren einen ungültigen bisherigen
  Sortierkraftstoff automatisch, ohne gespeicherte Config Entries zu brechen.
- Nakordoni-Diagnosen enthalten keine präzisen `lat`-/`lng`-Koordinaten mehr;
  `radius_km` und die Standortberechnung bleiben unverändert.

### English

- Initial setup shows price-sorting fuel in a dedicated step and offers only the
  fuels selected in the preceding form.
- E5, diesel, and multi-fuel selections automatically repair an invalid prior
  sorting fuel without breaking stored Config Entries.
- Nakordoni diagnostics no longer contain precise `lat`/`lng` coordinates;
  `radius_km` and location calculation remain unchanged.

## [0.8.7] - 2026-10-29

### Deutsch

- Wartungsrelease ohne Änderungen an Providern, Datenmodellen, Entity-IDs oder Config Entries.
- Öffentliche Versionsangaben und Cache-Versionen auf Stable `v0.8.7` ausgerichtet.
- HACS-Marketplace-Validierung als GitHub-CI-Gate ergänzt.
- `v0.8.6` bleibt als unmittelbare Stable-Rollback-Version erhalten.

### English

- Maintenance release with no provider, data-model, entity-ID, or Config Entry changes.
- Public version references and cache versions aligned to Stable `v0.8.7`.
- HACS Marketplace validation added as a GitHub CI gate.
- `v0.8.6` remains available as the immediate Stable rollback.

## [0.8.6] - 2026-10-29

### Deutsch

- Veröffentlicht die in `v0.8.6-beta.1` geprüften Nakordoni-v2-Diagnosemetadaten.
- Bewahrt optionale Feldtoleranz, Preisfrische, Währungsgrenzen, Provider-Fallbacks sowie bestehende Entity- und Config-Entry-Identitäten.

### English

- Releases the Nakordoni v2 diagnostic metadata validated in `v0.8.6-beta.1`.
- Preserves optional-field tolerance, price freshness, currency boundaries, provider fallbacks, and existing entity/config-entry identities.

## [0.8.6-beta.1] - 2026-10-29

### Deutsch

- Ergänzt die vorhandenen Nakordoni-v2-Diagnosedaten um dynamische, ausdrücklich nicht dauerhafte Abdeckungsmetadaten (`sparse_coverage`, `measured_at`, `fuel_type_note`) sowie defensive Marktfilter-Hinweise.
- Reicht Währungssymbole, lokale Kraftstoffnamen, Labels, Stations-Grade, frischestes Preisalter und Stations-Veraltung ergänzend an Home Assistant durch.
- Bewahrt `confirmed_at`/`age_hours`/`stale`, `station_ref`, Preis-Währungsgrenzen, Provider-Fallbacks und bestehende Entity- und Config-Entry-Identitäten.

### English

- Adds the existing Nakordoni v2 diagnostics with dynamic, explicitly non-permanent coverage metadata (`sparse_coverage`, `measured_at`, `fuel_type_note`) and defensive market-filter notices.
- Exposes currency symbols, local fuel names, labels, station grades, freshest price age, and station-level staleness as additive Home Assistant data.
- Preserves `confirmed_at`/`age_hours`/`stale`, `station_ref`, currency-safe price comparisons, provider fallbacks, and existing entity/config-entry identities.

## [0.8.5] - 2026-10-26

### Deutsch

- Nakordoni-v2-Unterstützung für dokumentierte Kraftstoffarten, stabile
  Stationsidentifikation und dynamische Länderabdeckung.
- Preisfrische berücksichtigt `confirmed_at`, `age_hours` und `stale`; alte
  Nakordoni-Cachepreise werden nicht künstlich fortgeführt.
- Preisvergleiche mischen keine unterschiedlichen Währungen; Empty-Reasons,
  Provider-Hinweise, Radius- und Stationslimits werden diagnostiziert.
- Bestehende Config Entries, Karteneinstellungen und die Lovelace-Modi bleiben
  kompatibel; `v0.8.4` bleibt als Rollback-Version verfügbar.

### English

- Adds Nakordoni v2 support for documented fuel types, stable station identity,
  and dynamic country coverage.
- Price freshness uses `confirmed_at`, `age_hours`, and `stale`; old Nakordoni
  cached prices are not artificially continued.
- Price comparisons never mix currencies; empty reasons, provider notices,
  radius and station limits are exposed diagnostically.
- Existing Config Entries, card settings, and Lovelace modes remain compatible;
  `v0.8.4` remains available as a rollback version.

## [0.8.5-beta.1] - 2026-10-26

### Deutsch

- Nakordoni-v2-Vertrag für dokumentierte Kraftstoffarten, `station_ref`, dynamische Abdeckung und leere 200-Ergebnisse erweitert.
- Preisfrische verwendet `confirmed_at`, `age_hours` und `stale`; Preise über sieben Tage werden nicht als aktuell hervorgehoben.
- Währungen werden beim Preisvergleich nicht miteinander vermischt; alte Nakordoni-Cachepreise nach 90 Tagen werden nicht fortgeführt.
- Radius-/Limit-Grenzen, Provider-Hinweise und lokalisierte Empty-Reasons werden transparent diagnostiziert.

### English

- Extends the Nakordoni v2 contract for documented fuel types, `station_ref`, dynamic coverage, and empty HTTP-200 results.
- Price freshness uses `confirmed_at`, `age_hours`, and `stale`; prices older than seven days are not treated as current highlights.
- Explicit currencies are never compared numerically; Nakordoni cached prices older than 90 days are not continued.
- Radius/limit caps, provider notices, and localized empty reasons are exposed transparently.

## [0.8.4] - 2026-10-21

- Stable release of the complete v0.8.4 card cycle.
- Adds Detailed, Compact, and Individual modes with per-card sorting, price
  fuel, visible station count, header/station fields, density, dividers, and
  optional Highlights + list layout.
- Keeps existing YAML cards, Config Entries, provider fetching, and update
  behavior compatible.
- Removes empty header controls wrappers and prevents duplicate dividers across
  all visibility combinations; the stable frontend cache key is `v=0.8.4`.

## [0.8.4-beta.6] - 2026-10-21

- Leeren Refresh-Wrapper entfernt, wenn der Abrufmodus ausgeblendet und der
  Kartenmodus automatisch ist.
- Berechnete Kopfbereich-Rahmen und Abstände für alle drei Darstellungen sowie
  die Sichtbarkeitskombinationen regressionsgeprüft.
- Frontend-Cache-Key auf `v=0.8.4-beta.6` aktualisiert.

## [0.8.4-beta.5] - 2026-10-21

- Kopfbereich in einen gemeinsamen Stack sichtbarer Sektionen überführt.
- Doppelte Trennlinien und leere Kopfbereich-Wrapper bei deaktivierten Optionen entfernt.
- Verhalten für Titel/Metadaten, Abrufmodus, Diagnose und Aktualisieren in allen drei Darstellungen vereinheitlicht.
- Frontend-Cache-Key auf `v=0.8.4-beta.5` aktualisiert.

## [0.8.4-beta.4] - 2026-10-21

- Individuelle Stationen kompakter und ohne doppelte Entfernung gerendert.
- Abrufmodus-Label verschwindet vollständig, wenn die Option deaktiviert ist.
- Trennlinien, responsive Kacheln und deaktivierte Felder visuell auditiert.
- Standardtitel-Hinweis im Karteneditor ergänzt.
- Frontend-Cache-Key auf `v=0.8.4-beta.4` aktualisiert.

## [0.8.4-beta.3] - 2026-10-21

- Vollständiger visueller Audit der Lovelace-Karteneditoroptionen.
- Trennlinien werden in allen Listenlayouts zuverlässig ein- und ausgeblendet.
- Individuelle Entfernungen erscheinen nicht mehr doppelt.
- Deaktivierte Logos, Navigation und Preise hinterlassen keine leeren Grid-Spalten.
- Responsive Kachel- und Dichte-Regressionen mit Chromium dokumentiert.
- Frontend-Cache-Key auf `v=0.8.4-beta.3` aktualisiert.

## 0.8.4-beta.2 — Responsive tiles, denser individual lists, and editor cleanup

- Makes the Individual **Highlights + list** layout use compact responsive tiles;
  at 390 CSS pixels the nearest and cheapest tiles remain side by side, while
  a genuinely narrower card stacks them without overflow.
- Keeps the nearest/cheapest priority and labels shared across Detailed,
  Compact, and Individual modes; the same station remains one tile with both
  labels when it wins both priorities.
- Makes Individual compact density affect the complete station row, combining
  status, distance, provider, and freshness into one metadata line.
- Removes the duplicate navigation checkbox and groups editor options with
  left-aligned checkbox controls.
- Updates the frontend cache key and generated bundle to `v=0.8.4-beta.2`.

## 0.8.4-beta.1 — Three card layouts and per-card display settings

- Adds Detailed, Compact, and Individual Lovelace modes while preserving the
  v0.8.3 compact and legacy detailed defaults.
- Adds per-card sorting, price-sorting fuel, visible station limit, header and
  station-field toggles, density, dividers, and optional highlights plus list.
- Keeps integration options as non-destructive legacy fallbacks; card settings
  do not change provider polling, cache, credentials, or API requests.
- Adds a cache-busting frontend version `v=0.8.4-beta.1` and documents why an
  already-open browser tab may still need one dashboard reload.
- Adds regression coverage for individual layouts, card-local sorting,
  duplicate-free highlights, legacy YAML compatibility, and no provider calls.

## 0.8.3 — Unified station prioritization

- Priorisiert in Kompakt- und Ausführlich-Ansicht dieselbe Tankstellenliste: Nächste zuerst, danach die günstigste unterschiedliche Tankstelle für den konfigurierten Kraftstoff.
- Bei identischer Tankstelle werden beide Kennzeichnungen gemeinsam dargestellt; doppelte Sonderkarten entfallen vollständig.
- Die restlichen Tankstellen behalten die konfigurierte Entfernungs- oder Preissortierung mit deterministischen Tie-Breakern.
- Fehlende Preise und Entfernungen werden nicht als null interpretiert; Provider, Abrufmodus, Navigation und bestehende YAML-Karten bleiben unverändert.
- Ergänzt gemeinsame Frontend-Regressionstests und 390px-/Desktop-/Dark-Mode-Abnahme.

## 0.8.2 — Compact station rows

- Korrigiert den Kompaktmodus für die vollständige normale Tankstellenliste.
- Zeigt Logo, einzeiligen Namen, Adresse sowie Öffnungsstatus und Entfernung in einer dichten Zeile; Preise und Navigation bleiben direkt erreichbar.
- Entfernt Providerzeilen und doppelte Sonderkarten aus dem Kompaktmodus, ohne die ausführliche Darstellung oder bestehende YAML-Karten zu ändern.
- Ergänzt Regressionstests und eine 390-CSS-Pixel-Chromium-Prüfung für fünf normale Tankstellen.

## 0.8.1 — Compact Lovelace card

- Added a compact display mode for newly created cards, with dense station rows, inline nearest/cheapest markers, responsive multi-fuel prices, and collapsible provider diagnostics.
- Existing YAML cards without display_mode retain the detailed presentation for compatibility.
- Added frontend regression coverage for compact rendering, legacy configuration, markers, diagnostics, and multi-fuel prices.

## 0.8.0 — Stable release

- Stabilisiert automatischen und manuellen Abruf mit persistiertem Cache und
  letztem erfolgreichen Abruf über Neustarts hinweg.
- Vereinheitlicht providerbezogene Verfügbarkeit, Mindestintervalle,
  Retry-/Rate-Limit-Cooldowns, Kontingente und Fallback-Auswahl.
- Zeigt Nakordoni-Kontingente sowie Datenalter getrennt von unbekannten
  Tankerkönig-/Petromap-Kontingenten an.
- Korrigiert die lokale Ländererkennung bei später eintreffenden GPS-Events
  im manuellen Modus, ohne Provider- oder Usage-Abfragen auszulösen.
- Verbessert Sperrgrund-, Countdown- und Lovelace-Statusanzeige.
- Behält bestehende Config Entries, Stationscache, Abrufmodi, Navigation,
  Tankstellenliste und Markenlogos kompatibel.
- Gegenüber v0.7.3: keine Live-Provider-/OAuth-Aufrufe in der Release-Prüfung;
  Providerverfügbarkeit, Quoten, Marktberechtigungen und Preise bleiben von
  externen Verträgen und Konten abhängig.

## 0.8.0-beta.8 — GPS- und Ländererkennung im manuellen Modus

- Gültige Tracker-Positionen aktualisieren den lokalen Länder-Kontext auch im manuellen Abrufmodus.
- Die Statusattribute und Provider-Verfügbarkeit werden nach der lokalen Auflösung ohne Seitenreload aktualisiert.
- GPS-Events im manuellen Modus lösen weiterhin weder Tankstellen- noch Usage-Abfragen oder automatische Refreshes aus.
- Persistenz, Cache, Provider-Cooldowns und Fallback-Regeln bleiben unverändert.

## 0.8.0-beta.7 — Länder-Kontext und gemeinsame Providerentscheidung

- Providerverfügbarkeit und manuelle Abruffreigabe verwenden denselben Länder- und Providerkontext.
- Tankerkönig wird nicht mehr fälschlich als verfügbar gemeldet, wenn das Land unbekannt ist; ein zulässiger Tankerkönig bleibt unabhängig von veralteten Nakordoni-Metadaten nutzbar.
- `country_unknown`, `unsupported_country`, Markt- und Kontingentsperren werden geheimnisfrei diagnostiziert.
- Der Sperrgrund enthält nur tatsächlich blockierende Provider; die Lovelace-Karte zeigt konkrete Gründe statt einer pauschalen Meldung.
- Länder-Kontext wird ohne Koordinaten oder Zugangsdaten persistiert und nach Neustart altersabhängig wiederhergestellt.

## 0.8.0-beta.6 — Nakordoni-Verfügbarkeit und Fallback-Gründe

- Explizite Nakordoni-Marktberechtigungen aus geeigneten Usage-Metadaten werden für API-Key und OAuth2 synchronisiert.
- Numerische Kontingent-/Markt-Zähler werden nicht als Länderberechtigungen interpretiert; unvollständige Daten überschreiben keine bestätigten Berechtigungen.
- Kontingent null sperrt den Provider vorab; unbekannte oder veraltete Kontingente bleiben ausdrücklich unbekannt.
- Providerbezogene Verfügbarkeitsgründe werden an die Lovelace-Karte übertragen; Tankerkönig-Cooldown und Nakordoni-Marktabdeckung werden getrennt dargestellt.
- Der globale Countdown wird nur aus einer Backend-Prüfung abgeleitet, die nach Ablauf tatsächlich einen zulässigen Abruf erwarten lässt; einzelne Provider-Cooldowns bleiben separat sichtbar.
- Persistierte Usage-/Marktdaten werden vor der ersten Auto-Auswahl wiederhergestellt, ohne zusätzliche Statusaufrufe.

## 0.8.0-beta.5 — Status, Kontingent und Startup-Härtung

- Provider-Cooldowns werden je Provider mit einer backendseitigen absoluten Endzeit dargestellt.
- Der manuelle Abrufbutton berücksichtigt zulässige Ersatzprovider und bleibt bei einem verfügbaren Fallback freigegeben.
- Nakordoni-Kontingente werden ausschließlich aus vorhandenen Usage-Daten angezeigt; Tankerkönig und Petromap melden unbekannte Kontingente statt Schätzungen.
- Persistierter Stationscache und letzter erfolgreicher Abruf werden beim Start berücksichtigt; frische automatische Caches lösen keinen vorzeitigen Providerabruf aus.
- Startup-Abrufe werden verzögert, dedupliziert und respektieren Cooldown, Retry-After, Kontingentdaten und Provider-Fallback.

## 0.8.0-beta.4 — Provider fallback hardening

- Fallback im Auto-Modus ist auf Netzwerk-, Timeout-, HTTP-5xx- und HTTP-429-Fehler begrenzt.
- Authentifizierungs-, Berechtigungs-, Kontingent-, Payload- und Konfigurationsfehler lösen keinen stillen Providerwechsel aus.
- Persistierte Nakordoni-Marktberechtigungen werden nach einem HA-Neustart wieder in die Auto-Auswahl übernommen.
- Provider-Cooldowns werden auch vor einem Fallback-Kandidaten berücksichtigt.
- Geheimnisfreie Fallback-Diagnostik und verständliche Lovelace-Statusmeldungen ergänzt.

## 0.8.0-beta.3 — Manual fetch cooldown and provider diagnostics

- Disable the manual-fetch button from the backend-provided provider cooldown;
  show a German/English countdown and refresh the HA state at expiry without a
  provider request.
- Separate mode-control failures, manual-refresh failures, cooldowns,
  provider responses, rate limits/quotas, missing location, and network/timeouts
  while retaining cached stations and clearing recovered errors.
- Keep API-fetch age separate from provider-price age; stale provider prices are
  marked without promising that a fresh API response makes every price current.
- Harden Tankerkönig HTTP-status and response-shape classification without
  logging or exposing API keys, tokens, or raw response bodies.
- Add regression coverage for cooldown UX, race-time server rejection, stale
  provider prices, provider diagnostics, multi-entry modes, and persistence.
- Prepared as a GitHub pre-release candidate; no live provider/OAuth or
  productive Home Assistant validation is implied.

## 0.8.0-beta.2 — Practice-test hotfix

- Fix the `set_fetch_mode` service handler so automatic/manual mode changes
  persist through the actual Home Assistant service call.
- Keep the confirmed backend mode in the Lovelace card while a change is in
  flight; show control errors without hiding existing station data.
- Keep manual-refresh errors local to the controls and clear them after a
  successful action; fresh successful manual results are not stale merely
  because manual mode is active.
- Add regression coverage for both control services, permissions, multiple
  Config Entries/cards, error recovery, station preservation, timestamps,
  frontend tests, and generated bundle synchronization.
- Prepared as a GitHub pre-release candidate; no productive HA, provider, or
  OAuth calls are implied.

## 0.8.0-beta.1 — Beta release

- Add a per-Config-Entry automatic/manual station-fetch mode; existing entries
  default to automatic.
- Disable scheduled, movement, startup-recovery, reload, and adaptive provider
  requests in manual mode while retaining the persisted station cache.
- Add an administrator-protected, single-entry manual refresh service and card
  controls with in-flight/double-request protection.
- Expose fetch mode and safe refresh status in Overview attributes and diagnostics.
- Published as a pre-release; no productive Home Assistant/browser practice test
  or complete live provider/OAuth test is implied.

## 0.7.3 — Nakordoni fuel and address normalization

- Normalize Nakordoni fuel metadata for single-fuel requests so E10 cheapest
  station highlights are populated correctly.
- Preserve structured and provider-formatted Nakordoni addresses without
  geocoding or inventing missing fields.
- Exclude explicitly stale prices from current cheapest-station selection.
- Keep existing Config Entries, Lovelace cards, coordinate-based navigation,
  Tankerkönig, and Petromap behavior compatible.
- Keep the frontend resource cache key at `v=0.7.3`; no live provider API or
  OAuth test is implied by this release.

## 0.7.2 — Provider-neutral station highlights

- Include nearby and cheapest station highlights when the provider does not
  report an opening status.
- Continue excluding explicitly closed stations and prefer known-open stations
  on equal distance or price.
- Use deterministic station selection across Tankerkönig, Nakordoni, and
  Petromap without changing existing Config Entries, sensor attributes, or
  Lovelace YAML configuration.
- Keep the frontend resource cache key at `v=0.7.2`; no live provider API or
  OAuth test is implied by this release.

## 0.7.1 — Stable hotfix

- Discover integration-owned overview sensors in the Lovelace editor even
  when Home Assistant reports them as `unavailable` and omits integration
  attributes.
- Centralize overview discovery for the card, editor, stub configuration, and
  entity suggestions while preserving multi-entry, disabled-entity, foreign-
  sensor, and direct YAML entity behavior.
- Keep the frontend resource cache key at `v=0.7.1`; live provider and OAuth
  validation are not implied by this release.

## 0.7.0 — Stable release

- Promote the tested provider, OAuth2/PKCE, account-usage, quota, Trip Pass,
  market-permission, fallback, cooldown, and diagnostics features to stable.
- Replace the six legacy station-brand SVGs with their matching normalized PNG
  files from the supplied archive; the final bundle contains 60 local PNGs.
- Preserve exact provider-name aliases, neutral fallback behavior, local-only
  resource loading, and the documented rights/trademark caveats.
- Keep the stable frontend cache key at `v=0.7.0`; no live OAuth callback or
  provider API test is implied by this release.

## 0.7.0-beta.8 — Logo cache invalidation and provider-name matching

- Bump the local Lovelace resource URL to `v=0.7.0-beta.8` so Home Assistant
  cannot retain the beta.6 bundle after the beta.7 logo update.
- Resolve the reported `Eni (Agip Eni)` and `OIL! Tankstelle Sulzbach` names
  through explicit aliases to the existing local assets, without broad
  substring matching or changing the neutral fallback.
- Keep all 60 local logo resources, provider priorities, cooldowns, OAuth/API
  compatibility, and Nakordoni account-usage behavior unchanged.
- Bound the options OAuth callback, require a positive `expires_in`, and
  expose explicit timeout/error outcomes for failed token exchange.

## 0.7.0-beta.7 — Nakordoni account usage and complete local station logos

- Add the documented `GET /api/v2/account/usage` call for Nakordoni API-key and OAuth credentials, rate-limited to at most once per 15 minutes.
- Expose cheap-quota calls remaining, quota reset timestamp, Trip Pass state, quota classes, market allowance, and official upgrade/pass links through Home Assistant sensors and secret-free diagnostics.
- Preserve documented `quota_exceeded`, `market_not_allowed`, and `integration_product_not_allowed` classifications without inventing response fields or payment handling.
- Bundle 54 normalized PNG logos from the supplied 66-file archive alongside the six separately sourced local SVGs. Exclude the generic `404.png`/`svg.png` files, duplicate copies, and archive variants already covered by canonical SVGs; decode mislabeled JPEGs to PNG.
- Document the exact upstream asset directory, MIT repository license, missing per-image license, and explicit branch-level authorization. This is a redistribution basis for the beta assets, not a trademark license or endorsement.
- Keep strict brand normalization, neutral fallback, existing providers, cooldowns, OAuth/API-key compatibility, and station-card behavior.

## 0.7.0-beta.6 — Nakordoni OAuth, markets, and fallback policy

- Keep OAuth2/PKCE as the preferred Nakordoni setup while retaining manual API-key entries and OAuth-only detection.
- Track approved, granted, allowed, and available Nakordoni markets separately and expose only secret-free market diagnostics.
- Treat `market_not_allowed` as a permission result, not a generic service outage; missing market metadata never grants Auto eligibility.
- Apply DE, AT, and other-country provider priorities with controlled fallback after an eligible provider failure.
- Preserve provider cooldowns, cache invalidation, adaptive polling, strict multi-fuel handling, and the disabled HVO100 mapping until Nakordoni confirms it.

## 0.7.0-beta.5 — Provider cooldowns and Auto-mode correctness

- Track persisted request timestamps per provider; migrate legacy global
  timestamps without allowing an old Auto-mode provider to block a new one.
- Allow an immediate request after an Auto provider switch when the selected
  provider has no active cooldown, while retaining provider limits and retry
  deduplication.
- Bind the station cache to its effective provider so prices from a previous
  provider are never exposed as current data after a switch.
- Recognize Nakordoni OAuth-only entries as configured without exposing tokens
  or API keys, and keep confirmed country/price capability checks strict.
- Extend diagnostics with effective provider, selection reason, cooldown/retry,
  cache, and credential-mode fields.

## 0.7.0-beta.4 — Cache and cooldown correctness

- Distinguish valid provider results, including genuine empty responses, from
  historical request timestamps.
- Do not expose `[]` during cooldown when provider-scoped cache invalidation has
  discarded the current result.
- Preserve stale valid station data during transient provider failures and keep
  provider adapters unchanged.
- Add regression coverage for invalidated-cache reloads, empty results,
  cooldown behavior, and result validity tracking.

## 0.7.0-beta.3 — Nakordoni and availability hotfixes

- Fix Nakordoni API-key requests by binding the aiohttp response returned from
  the request context manager before reading headers, status, or JSON.
- Preserve a successful empty provider response as `[]` during cooldown and
  transient provider failures instead of turning it into `None` and making
  all sensors unavailable.
- Mark retained results stale during temporary failures so old prices are not
  presented as current.
- Preserve provider-scoped cache invalidation, API-key installations,
  OAuth2 support, automatic provider selection, and the protected
  `mobile_fuel_stations.probe_nakordoni` service.

## 0.7.0-beta.2 — Protected Nakordoni diagnostics

- Add the administrator-only `mobile_fuel_stations.probe_nakordoni` service
  for one targeted Nakordoni request using the existing Home Assistant API-key
  or OAuth2 credential path.
- Keep the probe outside the coordinator, station cache, sensor state, and
  automatic provider selection; reject concurrent probes for one entry and do
  not retry automatically.
- Return only redacted status, quota, latency, station/price counts, price age,
  and coverage hints. API keys, tokens, raw payloads, station identities, and
  complete coordinates are excluded.
- Nakordoni OAuth remains experimental and has not been verified against a
  real live login.

## 0.6.1 — Stable release

- Promote the tested adaptive GPS refresh and persisted cooldown-cache recovery
  to the stable `v0.6.1` release.
- Keep adaptive updates disabled by default; when enabled, use validated GPS
  speed bands of 15, 5, 2, and 1 minute, subject to provider cooldowns and
  rate limits.
- Restore matching station data immediately after reload as `data_stale=true`
  and schedule one deduplicated provider refresh after cooldown expiry.
- Preserve existing config entries, provider selection, options, entities, and
  the independently versioned `0.6.0` frontend component.

## 0.6.1-beta.3 — Persisted startup cache and cooldown recovery

- Persist the last validated station result in the existing Home Assistant Store.
- Restore matching results as visibly stale data after reload/startup.
- Schedule one provider refresh after the Tankerkönig cooldown instead of
  exposing sensors as unavailable.
- Reject malformed or differently scoped cached data and clean up cooldown
  tasks during unload.

## 0.6.0 — Stable release

- Promote the validated beta.6 functionality to the stable `v0.6.0` release.
- Keep the six bundled brand logos reliable through normalized brand matching,
  station-name fallback, and a generic fallback for unknown brands.
- Include startup GPS recovery after approximately 3, 10, and 30 seconds,
  slower one-minute checks, bounded provider backoff, Retry-After handling,
  stale-cache preservation, and request deduplication.
- Preserve the Home Assistant Core polling lifecycle, movement refresh,
  provider selection, entity compatibility, and the complete German/English
  documentation.

## 0.6.0-beta.6 — Brand matching and repository documentation

- Resolve the six bundled logos from normalized brand variants and supported
  brand names when a provider leaves `brand` empty or verbose.
- Keep unknown brands and failed local assets on the generic pump fallback.
- Archive historical release notes under `docs/releases/` without changing
  their contents or release history.
- Refresh the German and English documentation and provider capability matrix.

## 0.6.0-beta.5 — Startup GPS recovery

- Add bounded startup recovery checks after approximately 3, 10, and 30
  seconds, followed by one-minute checks until GPS becomes available or the
  entry is unloaded.
- Track both state changes and state-reported GPS attribute updates so a
  tracker that keeps the same state string can still trigger recovery.
- Deduplicate startup, GPS-event, and timer triggers; preserve Core polling
  and movement refresh behavior.
- Add bounded transient-provider backoff with jitter, Retry-After enforcement,
  stale-cache preservation, and permanent-error termination.
- Extend secret-free diagnostics with recovery attempts, triggers, deadlines,
  GPS event metadata, in-flight state, and error classification.

## 0.6.0-beta.4 — Coordinator polling lifecycle fix

- Fix the collision with Home Assistant Core's `_schedule_refresh` method so
  the normal `DataUpdateCoordinator` polling timer remains Core-controlled.
- Delegate coordinator shutdown to Home Assistant Core after cancelling the
  integration's movement-recovery task and GPS listener.
- Report an explicit UNKNOWN polling-callback state while Core is refreshing,
  instead of claiming that periodic polling is absent.
- Add regression coverage for six listeners, three regular poll cycles after
  an initial GPS miss, scheduler preservation, shutdown cleanup, and diagnostics.
- Preserve provider selection, GPS recovery, stale-data behavior, frontend
  behavior, and bundled brand assets.

## 0.6.0-beta.3 — Coordinator lifecycle diagnostics

- Add safe runtime diagnostics for coordinator identity, listener registration,
  polling interval/scheduling, update/provider attempts, GPS listener state, and
  startup-recovery task state without exposing coordinates or credentials.
- Add lifecycle regression coverage for the actual Home Assistant coordinator
  listener registration path and repeated polling after an initial GPS miss.
- No speculative polling or retry behavior change is included because the live
  beta.2 root cause was not proven.

## 0.6.0-beta.2 — Startup recovery and safe logo defaults

- Close the startup race by re-checking the tracker after the initial setup
  refresh and scheduling exactly one deduplicated recovery refresh when GPS is
  already valid.
- Return unavailable data for missing GPS or a provider failure before the
  first result; reserve state `0` for a successful provider search with no
  matching stations.
- Cancel outstanding movement/recovery tasks and unsubscribe the GPS listener
  during unload.
- Enable brand-logo lookup for new cards by default while preserving an
  explicit `show_brand_logos: false` opt-out and all safe local-path checks.
- Bundle six sanitized, locally served SVG logos (Aral, Shell, JET,
  TotalEnergies, ORLEN, and OMV) with source URLs, SHA256 hashes, and explicit
  residual trademark-risk notes in `BRAND_LOGOS.md`.
- Keep unresolved provider brands on the gas-pump fallback; user-owned local
  overrides and the explicit `show_brand_logos: false` opt-out remain supported.

## 0.6.0-beta.1 — User-owned station brand logos

- Added provider-independent brand alias resolution from the existing `brand`
  attribute for Aral, Shell, Esso, JET, Total/TotalEnergies, HEM, AVIA,
  ORLEN, OMV, Q1, and Raiffeisen.
- Added opt-in `show_brand_logos` and configurable local `logo_path` options.
- Rendered user-owned logos in station rows and nearest/cheapest highlights with
  constrained aspect-ratio-safe layout, alt text, and image-error fallback.
- Rejected external logo URLs, traversal paths, and unsafe provider-derived
  filenames; no logo CDN or bundled third-party artwork is used.
- Stable `v0.5.1` behavior remains the default when logos are not enabled.
- Brand image rights remain the user's responsibility; the beta ships no brand
  artwork.
- Kept config-entry setup alive when the GPS tracker is temporarily unavailable
  or a provider has a transient startup failure; the first valid tracker state
  now schedules one automatic refresh without a manual integration reload.
- Added regression coverage for startup GPS recovery, transient provider
  recovery, listener deduplication, and repeated reload cleanup.

## [0.5.1] — Responsive card and load recovery

- Added a responsive layout using container queries and a single-column station list.
- Show the actual data source for each result and distinguish stale data from
  unavailable data, including automatic recovery when data becomes available again.
- Improved visible error diagnosis for provider and runtime failures.
- Added an idempotent custom-element registration fallback on the browser
  `load` event to recover from a frontend registry/load-order race.
- The sporadic Microsoft Edge/iOS Companion loading issue remains unverified
  in the production Home Assistant environment and is not claimed as fully fixed.
- Known `npm audit` warnings in development dependencies remain documented and
  were not addressed with an unreviewed major upgrade.

## [0.5.0] — Stable release

- Added multi-provider selection for Tankerkönig, Petromap, and Nakordoni with
  automatic selection limited to enabled and configured providers.
- Added support for simultaneous E5, E10, Diesel, LPG, and HVO100 selection,
  per-fuel price comparison, combined station cards, and stable station slots.
- Added separate credential management, safe key replacement/removal, and
  provider-specific access status based on actual provider requests.
- Added distance and explicit-fuel price sorting, nearest/cheapest highlights,
  navigation, compact responsive dashboard presentation, GPS movement updates,
  and E10-to-E5 fallback notices.
- Added the approved Home Assistant branding, repository social-preview asset,
  complete German/English documentation, and user-facing API-key guides.
- Preserved existing config entries, credentials, entity IDs, dashboard
  resources, provider fallbacks, and sensor compatibility.
- Nakordoni live authorization remains an external prerequisite.

## 0.5.0-beta.12 — Provider status and repository branding

- Carry the provider-status fix into the release so successful provider-owned
  requests are reflected after coordinator/options-flow reload boundaries.
- Keep provider status provider-specific: an unused provider remains untested,
  and opening the options flow does not trigger network requests.
- Reduce the first options-page description to compact provider-mode and access
  status lines while keeping the native Home Assistant form order.
- Add a 1280×640 GitHub social-preview asset based on the approved logo; the
  GitHub Settings upload remains a manual repository action.
- Update the German and English README files and the versioned card resource
  reference for beta.12. Nakordoni live authorization remains pending.

## 0.5.0-beta.11 — Separate credential management and provider status

- Save general options without forcing an API-key form; credential management
  is an explicit separate step.
- Show localized, non-secret provider status on the first options page.
- Persist only status and timestamp metadata from real provider requests;
  stored keys are never treated as validated automatically.
- Reset a provider's status after explicit key replacement or removal.
- Retain the beta.10 multi-provider, fuel, mobile-card, branding, and
  backwards-compatibility behavior.

## 0.5.0-beta.10 — Compact multi-provider mobile cards

- Kept the tested multi-provider checkbox flow and secure API-key status,
  replacement, removal, and beta.9 migration behavior.
- Reduced mobile station-card spacing while keeping names and addresses
  wrapping, prices/status visible, and navigation touch targets accessible.
- Merged nearest and per-fuel cheapest highlights for the same station only
  when its stable station identity matches; different stations remain separate.
- Added frontend regressions for highlight deduplication and long station
  details. Nakordoni live authorization remains provider-dependent.
- Reworked the German and English README files to document the beta.10
  provider coverage, API-key lifecycle, HACS setup, mobile card, privacy, and
  known limitations.

## 0.5.0-beta.9 — Non-blocking country initialization

- Load the offline country dataset once through Home Assistant's executor
  during config-entry setup, eliminating synchronous file reads from the event
  loop during coordinator refreshes.
- Cache failed or unavailable dataset loads as an empty result so repeated GPS
  updates fail open without repeated disk access.
- Retain the beta.8 options-flow translations, multi-fuel sorting behavior,
  responsive card, and approved local branding unchanged.
- Nakordoni live authorization remains provider-dependent.

## 0.5.0-beta.8 — Correct multi-fuel results and mobile presentation

- Stations are shown once with all available selected-fuel prices on one card.
- Nearest is distance-based; cheapest stations are calculated independently per fuel.
- Added explicit distance/price sorting and a required price-sorting fuel.
- Completed German and English flow labels and automatic provider mode for new installations.
- Included approved local branding and responsive mobile card improvements.
- Nakordoni live authorization remains provider-dependent.

## 0.5.0-beta.7 — Multi-fuel selection and provider-aware results

- Added selectable Super E5, Super E10, Diesel, LPG and HVO100 fuel types.
- Preserved legacy single-fuel configuration while storing canonical multi-fuel values.
- Added per-station fuel metadata, namespaced multi-provider station IDs and explicit E10-to-E5 fallback metadata.
- Extended the frontend card to show the selected fuel per station and multi-fuel summaries.
- Nakordoni remains implemented behind its documented, externally blocked live authorization; no unverified HVO100 capability is enabled.

## 0.5.0-beta.6 — Nakordoni failure diagnostics

- Added safe Nakordoni rate, quota, permission, and first-refresh diagnostics.
- No additional provider requests, credentials, or location data are stored or logged.

## 0.5.0-beta.5 — Nakordoni provider

- Added explicit Nakordoni support for diesel, E5, E10 and LPG.
- Added persistent Nakordoni credentials, privacy consent and provider-specific reauthentication.
- Added one-request nearby searches with price timestamps, stale metadata and quota headers.
- Added conditional `Data by nakordoni.eu` attribution in the dashboard card.
- Nakordoni is not part of Auto mode in this beta; HVO100 and multi-provider selection remain unsupported.

## 0.5.0-beta.4 — ConfigEntry migration version persistence

- Fixed persistence of the ConfigEntry version during the 1→2 migration.
- No provider or runtime behavior changes.

## 0.5.0-beta.3 — Atomic options and provider reloads

- Options changes now become active immediately after saving.
- Provider switches reload using the final persisted configuration.
- Fixed stale runtime state where saved LPG/provider settings could leave the previous coordinator active.

## 0.5.0-beta.2 — LPG fuel support

### Deutsch

- Petromap-LPG / Autogas ist als eigener Kraftstoff mit `fuelFamily=lpg`
  verfügbar.
- Tankerkönig wird für LPG nicht als unterstützt markiert.
- HVO100 bleibt blockiert, weil kein verifizierter providerbezogener
  API-Selektor vorliegt; es gibt keinen Diesel-Fallback.

### English

- Petromap LPG / Autogas is available as a distinct fuel using
  `fuelFamily=lpg`.
- Tankerkönig is not marked as LPG-capable.
- HVO100 remains blocked because no verified provider-specific API selector is
  available; no diesel fallback is used.

## 0.5.0-beta.2 — Provider UX

### Deutsch

- Die Geräteherstelleranzeige folgt jetzt dem konfigurierten Modus: Tankerkönig,
  Petromap oder eine stabile neutrale Anzeige für Auto.
- Providerwechsel sind über den Options Flow möglich, ohne Device-Identifier,
  Entity-IDs oder Unique-IDs zu verändern.
- Providerwechsel zeigen vor der ersten Petromap-Aktivierung die Privacy
  Disclosure und speichern nur die für den Zielmodus erforderlichen Credentials.
- Der Wechsel führt keine Petromap-Netzwerkrequests aus; die bestehende Runtime-
  und Request-Semantik bleibt unverändert.

### English

- Device manufacturer information now follows the configured mode: Tankerkönig,
  Petromap, or a stable neutral label for Auto.
- Provider switching is available through the options flow without changing
  device identifiers, entity IDs, or unique IDs.
- Switching to a Petromap-capable mode shows the privacy disclosure first and
  stores only the credentials required by the target mode.
- Switching performs no Petromap network request; existing runtime and request
  semantics remain unchanged.

## 0.5.0-beta.1 — Beta release

### Deutsch

- Provider-Abstraktion und Petromap-v2-Runtime-Unterstützung ergänzt.
- Offline-Country-Resolver und automatische Provider-Auswahl eingeführt:
  Deutschland nutzt Tankerkönig; Österreich nutzt Petromap für Diesel und E5.
- Auto-Einträge speichern getrennte Tankerkönig- und Petromap-Credentials.
- Privacy Disclosure und provider-spezifische Reauth-Flows bleiben erhalten.
- Petromap-Runtime verwendet pro Refresh höchstens eine Places-Seite; kein
  `/usage`-Aufruf im normalen Runtime-Refresh.
- AT/E10 bleibt in dieser Beta bewusst vor dem Netzwerk blockiert.
- Petromap runtime support is included in beta; real-world API access depends
  on the permissions of the configured Petromap developer key.

### English

- Added provider abstraction and Petromap v2 runtime support.
- Added the offline country resolver and automatic provider selection:
  Germany uses Tankerkönig; Austria uses Petromap for diesel and E5.
- Auto entries store separate Tankerkönig and Petromap credentials.
- Privacy disclosure and provider-specific reauthentication flows remain in
  place.
- Petromap runtime uses at most one Places page per refresh; normal runtime
  refreshes never call `/usage`.
- AT/E10 remains deliberately blocked before the network in this beta.
- Petromap runtime support is included in beta; real-world API access depends
  on the permissions of the configured Petromap developer key.

## 0.4.0 — Stable release

### Deutsch

#### Added

- Die Karte zeigt die nächste offene und die günstigste offene Tankstelle als
  getrennte Highlights.
- Beide Kandidaten werden aus der vollständigen Tankerkönig-Ergebnismenge vor
  der Begrenzung auf Stations-Slots bestimmt.
- Die Highlight-Navigation funktioniert auch für eine nächste Tankstelle
  außerhalb der sichtbaren Stations-Slots.

#### Changed

- Neue Tankerkönig-Radiuswerte sind auf das dokumentierte Maximum von 25 km
  begrenzt.
- Bereits gespeicherte größere Werte bleiben ladbar; API-Anfragen werden auf
  maximal 25 km begrenzt.
- Die automatisch registrierte Frontend-URL ist versionsabhängig und verhindert
  veralteten Card-JavaScript-Code nach Integrations-Updates.

#### Compatibility

- Keine neuen Entities oder Unique IDs.
- Bestehende Stations-Slots, Konfigurationen und Navigation bleiben kompatibel.
- Ein manueller Lovelace-Resource-Eintrag ist nicht erforderlich.

### English

#### Added

- The card shows separate highlights for the nearest open and cheapest open
  station.
- Both candidates are calculated from the complete Tankerkönig result set
  before the configured station-slot limit is applied.
- Highlight navigation also works when the nearest station is outside the
  visible station slots.

#### Changed

- New Tankerkönig radius values are limited to the documented maximum of 25 km.
- Existing larger stored values remain loadable; API requests are capped at
  25 km.
- The automatically registered frontend URL is versioned to prevent stale card
  JavaScript after integration updates.

#### Compatibility

- No new entities or unique IDs.
- Existing station slots, configurations, and navigation remain compatible.
- No manual Lovelace resource entry is required.

## 0.4.0-beta.2 — Versioned frontend URL

### Deutsch

- Die automatisch registrierte Frontend-URL enthält jetzt die
  Integrationsversion und verhindert dadurch veralteten JavaScript-Code nach
  einem Update.
- Ein manueller Lovelace-Resource-Eintrag ist weiterhin nicht erforderlich.

### English

- The automatically registered frontend URL now includes the integration
  version to prevent stale dashboard JavaScript after an update.
- No manual Lovelace resource entry is required.

## 0.4.0-beta.1 — Nearest and cheapest station

### Deutsch

- Übersichtssensor stellt strukturierte Kandidaten für die nächste und
  günstigste offene Tankstelle bereit.
- Die Auswahl erfolgt aus der vollständigen Tankerkönig-Ergebnismenge vor der
  Begrenzung auf Stations-Slots.
- Die Dashboard-Karte zeigt beide Kandidaten oberhalb der bestehenden Liste.
- Der API-Radius wird auf die dokumentierten 25 km begrenzt; bestehende höhere
  Werte werden beim Request defensiv begrenzt.

### English

- The overview sensor provides structured candidates for the nearest and
  cheapest open station.
- Selection is performed on the complete Tankerkönig result set before station
  slots are limited.
- The dashboard card shows both candidates above the existing list.
- API requests are capped at the documented 25 km radius; existing higher
  values are handled defensively.

## 0.3.1 — Stable release

### Deutsch

- Behebt die Card-Picker-Regression, durch die Mobile Fuel Stations als leerer,
  dauerhaft ladender Eintrag erscheinen konnte.
- Vorhandene Overview-Entities werden für die initiale Kartenkonfiguration
  robust erkannt.
- Fehlende Overview-Entities werden kontrolliert behandelt, ohne den Picker
  zum Absturz zu bringen.

### English

- Fixed the Home Assistant card-picker regression that could show Mobile Fuel
  Stations as an empty, permanently loading entry.
- Existing overview entities are detected robustly for the initial card
  configuration.
- Missing overview entities are handled safely without crashing the picker.

## 0.3.1-beta.1 — Card-picker hotfix test release

### Deutsch

- Behebt einen Fehler, bei dem die Mobile Fuel Stations Card im Home-Assistant-
  Card-Picker als leerer, dauerhaft ladender Eintrag erscheinen konnte.
- `getStubConfig` erkennt vorhandene Overview-Entities für die initiale
  Kartenkonfiguration.
- Fehlende Overview-Entities werden im Picker kontrolliert behandelt, ohne den
  Picker zum Absturz zu bringen.

### English

- Fixed an issue where Mobile Fuel Stations could appear as an empty,
  permanently loading entry in the Home Assistant card picker.
- `getStubConfig` detects existing overview entities for the initial card
  configuration.
- Missing overview entities are handled without crashing the picker.

## 0.3.0 — Stable release

### Deutsch

- Dashboard-Karte wird nach HACS-Installation und Home-Assistant-Neustart
  automatisch durch die Integration registriert.
- Neuinstallationen benötigen keinen manuellen Lovelace-Resource-Eintrag.
- Upgrade-Hinweis für bestehende v0.2.x-Installationen: alten manuellen
  Resource-Eintrag erst nach Update, Neustart und erfolgreichem Funktionstest
  über die Home-Assistant-Oberfläche entfernen.
- Duplicate-Load-Schutz für die Übergangsphase bleibt enthalten.
- Apple Karten, Google Maps, Waze, visueller Editor und bestehende
  Integration-/Sensor-Entities bleiben unterstützt bzw. unverändert.
- Sygic, Navigationsprovider-Logos, Tankstellenmarkenlogos und Brand-Badges
  sind nicht Bestandteil dieser Version.

### English

- The dashboard card is automatically registered by the integration after HACS
  installation and a Home Assistant restart.
- New installations do not require a manual Lovelace resource entry.
- For existing v0.2.x installations, remove the old manual resource entry only
  after updating, restarting, and successfully testing the card.
- Duplicate-load protection remains available for the transition period.
- Apple Maps, Google Maps, Waze, the visual editor, and existing
  integration/sensor entities remain supported or unchanged.
- Sygic, navigation-provider logos, fuel-brand logos, and brand badges are not
  part of this release.

## 0.3.0-beta.1 — First v0.3.0 beta

### Deutsch

- Dashboard-Karte wird nach HACS-Installation und Home-Assistant-Neustart
  automatisch durch die Integration geladen.
- Neue Installationen benötigen keinen manuellen Lovelace-Resource-Eintrag.
- Schutz gegen doppeltes Laden der Karte und des visuellen Editors ergänzt.
- Nutzer von v0.2.0 oder älter sollen den bisherigen manuellen Resource-Eintrag
  erst nach erfolgreichem Update, Neustart und Funktionstest entfernen.
- Navigation bleibt auf Automatisch, Apple Karten, Google Maps und Waze begrenzt;
  Sygic und visuelles Branding sind nicht Bestandteil dieser Beta.

### English

- The dashboard card is automatically loaded by the integration after HACS
  installation and a Home Assistant restart.
- New installations no longer require a manual Lovelace resource entry.
- Added duplicate-load protection for the card and visual editor.
- Users upgrading from v0.2.0 or earlier should remove the existing manual
  resource only after a successful update, restart, and functional test.
- Navigation remains limited to Automatic, Apple Maps, Google Maps, and Waze;
  Sygic and visual branding are not part of this beta.

## 0.2.0 — Stable release

### Deutsch

- Native Lovelace-Custom-Card mit visuellem Editor und automatischer
  Stationszuordnung ergänzt.
- Apple-Karten-, Google-Maps- und Waze-Navigation über explizite Providerwahl;
  AUTO verwendet Apple auf iOS/iPadOS und Google auf Android/Desktop.
- Dynamische sichtbare Stationsnamen bei stabilen Entity-IDs und Unique-IDs.
- HTTP-500 beim Öffnen der Integrationsoptionen behoben und OptionsFlow an die
  aktuelle Home-Assistant-API angepasst.
- Keine Breaking Changes und keine Config-Entry-Migration gegenüber v0.1.0.
- Versionslose Lovelace-Resource:
  `/mobile_fuel_stations/mobile-fuel-stations-card.js`.
- Sygic und providerbezogenes visuelles Branding sind nicht Bestandteil von
  v0.2.0 und für eine spätere Version vorgemerkt.

### English

- Added a native Lovelace custom card with visual editor and automatic station
  discovery.
- Added Apple Maps, Google Maps, and Waze navigation through explicit provider
  selection; AUTO uses Apple on iOS/iPadOS and Google on Android/desktop.
- Dynamic visible station names while keeping entity IDs and unique IDs stable.
- Fixed the HTTP 500 when opening integration options and updated the
  OptionsFlow for the current Home Assistant API.
- No breaking changes and no config-entry migration from v0.1.0.
- Versionless Lovelace resource:
  `/mobile_fuel_stations/mobile-fuel-stations-card.js`.
- Sygic and provider-specific visual branding are not part of v0.2.0 and are
  deferred to a later version.

## 0.2.0-beta.4 — Vierter Beta-Stand

### Deutsch

- HTTP-500-Fehler beim Öffnen der Integrationsoptionen über das Zahnrad behoben.
- Options-Flow an die aktuelle Home-Assistant-API angepasst; bestehende
  Config-Entries benötigen keine Migration.
- Neue Regressionstests für bestehende Config-Entries, leere Optionen,
  Defaultwerte und geschützte API-Key-Daten ergänzt.
- Apple Maps Directions und Google Maps Directions statt einfacher Ortssuche.
- AUTO-Plattformerkennung sowie explizite Auswahl Automatisch / Apple Karten /
  Google Maps verbessert.
- Entity-IDs und Unique-IDs bleiben unverändert; bestehende YAML-Karten bleiben
  kompatibel.
- Der kanonische versionslose Resource-Pfad bleibt unverändert.

### English

- Fixed the HTTP 500 when opening integration options from the gear icon.
- Updated the options flow for the current Home Assistant OptionsFlow API;
  existing config entries require no migration.
- Added regression coverage for legacy entries, empty options, defaults, and
  protected API-key data.
- Switched Apple Maps and Google Maps navigation from place search to directions.
- Improved automatic platform detection and explicit Automatic / Apple Maps /
  Google Maps provider selection.
- Entity IDs and unique IDs remain unchanged; existing YAML cards stay
  compatible.
- The canonical versionless resource path remains unchanged.

This remains a beta release for controlled HACS/Home Assistant testing.

## 0.2.0-beta.3 — Dritter Beta-Stand

### Deutsch

- Apple-Karten-, Google-Maps- und automatische Navigation ergänzt.
- Verbesserte iOS-Navigation sowie dauerhafte versionslose Lovelace-Resource.
- Beta-2-Tester müssen die Resource einmalig auf
  `/mobile_fuel_stations/mobile-fuel-stations-card.js` umstellen.
- Brand-Deduplizierung und sichtbare aktuelle Tankstellennamen verbessert.
- Visuellen Editor um den Navigationsanbieter erweitert.
- Zusätzliche Frontend-/Backend-Tests sowie reproduzierbares Bundle ergänzt.

### English

- Added Apple Maps, Google Maps, and automatic navigation.
- Improved iOS navigation and introduced a durable versionless Lovelace resource.
- Beta-2 testers must change the resource once to
  `/mobile_fuel_stations/mobile-fuel-stations-card.js`.
- Improved brand de-duplication and current visible station names.
- Extended the visual editor with navigation-provider selection.
- Added frontend/backend coverage and a reproducible runtime bundle.

This remains a beta release. Client handling of map links and browser/Companion
caching can still vary by platform.

## 0.2.0-beta.2 — Second beta

### English

- Added a visual Lovelace card editor with overview-entity selection.
- Added a navigation toggle and station navigation buttons for valid
  coordinates; station taps still open `more-info`.
- Improved the mobile header and brand de-duplication.
- Made German documentation the default HACS repository view.
- Added frontend coverage for editor, navigation, coordinate validation,
  language labels, and brand handling.

Navigation behavior depends on the client/platform. The Lovelace resource still
requires one manual registration, and the final UI/navigation behavior remains
under real-device validation.

### Deutsch

- Visuellen Lovelace-Karteneditor mit Overview-Entity-Auswahl ergänzt.
- Navigationsschalter und Navigationsbuttons für gültige Koordinaten ergänzt;
  Stations-Taps öffnen weiterhin `more-info`.
- Mobilen Header und Brand-Deduplizierung verbessert.
- Deutsche Dokumentation als HACS-Standardansicht eingerichtet.
- Frontend-Tests für Editor, Navigation, Koordinatenvalidierung, Sprache und
  Brand-Verarbeitung erweitert.

Das Navigationsverhalten hängt von Client/Plattform ab. Die Lovelace-Resource
muss weiterhin einmal manuell registriert werden; UI und Navigation werden noch
auf realen Geräten validiert.

## 0.2.0-beta.1 — Beta preview

### English

- Beta preview of `custom:mobile-fuel-stations-card`.
- Responsive, mobile-first display with price, distance, open/closed status,
  address, HA theme support, and station tap to `more-info`.
- Automatic station discovery through the additive `station_entities`
  overview attribute.
- Frontend bundle delivered with the HACS integration and deterministic cache
  versioning.
- No breaking configuration changes; existing v0.1.0 config entries remain
  compatible.

Known limitations: the Lovelace resource must currently be registered manually
once, there is no navigation adapter, and there is no visual card editor. This
is a beta release intended for testing.

### Deutsch

- Beta-Vorschau der `custom:mobile-fuel-stations-card`.
- Responsive Mobile-first-Darstellung mit Preis, Entfernung, Öffnungsstatus,
  Adresse, HA-Theme-Unterstützung und Stations-Tap für `more-info`.
- Automatische Stations-Erkennung über das additive Overview-Attribut
  `station_entities`.
- Frontend-Bundle wird mit der HACS-Integration ausgeliefert und deterministisch
  über die Versions-URL gecacht.
- Keine Breaking Changes; bestehende v0.1.0-Config-Entries bleiben kompatibel.

Bekannte Einschränkungen: Die Lovelace-Resource muss derzeit einmal manuell
registriert werden; Navigation und visueller Karteneditor sind noch nicht
enthalten. Diese Beta dient dem Test.

## 0.1.0

- Initial development release.
- Tankerkönig provider with dynamic latitude/longitude searches.
- Configurable diesel, E5, and E10 fuel types, radius, and station count.
- Regular polling with optional movement-triggered refreshes.
- Configurable movement threshold and cooldown.
- Overview sensor and stable station-slot sensors.
- Station prices, opening status, addresses, distances, and coordinates.
- Config flow, options flow, diagnostics, English/German translations, tests,
  and HACS custom-repository support.
- Standard and optional Mushroom dashboard examples.
- Platform-agnostic navigation documentation; no navigation-provider
  dependency is included.
