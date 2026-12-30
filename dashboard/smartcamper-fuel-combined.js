const fuels = [
  { id: "diesel", name: "Diesel", vehicle: "Wohnmobil" },
  { id: "e10", name: "Super E10", vehicle: "Pkw" },
];
const actions = {
  Grün: "Jetzt tanken",
  Gelb: "Warten lohnt sich voraussichtlich",
  Rot: "Aktuell überdurchschnittlich teuer",
  Neutral: "Kein nennenswerter Preisvorteil durch Warten",
  Grau: "Keine belastbare Prognose",
};
const tones = { Grün: "green", Gelb: "yellow", Rot: "red", Neutral: "neutral", Grau: "unknown" };
const time = new Intl.DateTimeFormat("de-DE", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Berlin" });
const date = new Intl.DateTimeFormat("de-DE", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit", timeZone: "Europe/Berlin" });
const axisTime = new Intl.DateTimeFormat("de-DE", { weekday: "short", hour: "2-digit", minute: "2-digit", timeZone: "Europe/Berlin" });
const euros = new Intl.NumberFormat("de-DE", { style: "currency", currency: "EUR" });
const fuelPrice = new Intl.NumberFormat("de-DE", { minimumFractionDigits: 3, maximumFractionDigits: 3 });
const axisPrice = new Intl.NumberFormat("de-DE", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const decimal = new Intl.NumberFormat("de-DE", { maximumFractionDigits: 1 });
const fmt = (formatter, value) => formatter.format(value * 1000);

export function recommendationState(state, attributes = {}) {
  const { quality, forecast, saving_per_liter, minimum_saving, window_start } = attributes;
  if (state === "Grau" && quality === "Aktuell" && Number.isFinite(forecast)
      && Number.isFinite(window_start) && Number.isFinite(saving_per_liter)
      && Number.isFinite(minimum_saving) && saving_per_liter < minimum_saving) {
    return "Neutral";
  }
  return Object.hasOwn(actions, state) ? state : "Grau";
}

function reading(state, unit, maximum = Infinity) {
  if (!state?.state?.trim() || state.attributes?.unit_of_measurement !== unit) return null;
  const value = Number(state.state);
  return Number.isFinite(value) && value >= 0 && value <= maximum ? value : null;
}

export function tankNotice(levelState, rangeState) {
  const level = reading(levelState, "%", 100);
  const range = reading(rangeState, "km");
  if (!(level != null && level <= 15) && !(range != null && range <= 80)) return null;
  const measures = [];
  if (level != null) measures.push(`${decimal.format(level)} % Tankfüllstand`);
  if (range != null) measures.push(`${decimal.format(range)} km Restreichweite`);
  return `Niedriger Tankstand laut letzter Fahrzeugmeldung: ${measures.join(", ")}. Bei Bedarf zeitnah tanken.`;
}

function node(tag, value, cls) {
  const element = document.createElement(tag);
  if (value !== undefined) element.textContent = value;
  if (cls) element.className = cls;
  return element;
}

const styles = `
  :host{display:block;color:#17212f;font-family:var(--primary-font-family,inherit)}
  ha-card{container-type:inline-size;padding:clamp(12px,2.4vw,24px);color:#17212f;overflow:hidden;
    background:linear-gradient(155deg,#f8f6fc 0%,#fff 72%);border:1px solid #dcd7e8;
    border-top:3px solid #9068d8;border-radius:18px;box-shadow:none}
  h2{color:#17212f;font-size:clamp(20px,3vw,27px);line-height:1.2;margin:0 0 16px}
  .offers{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;align-items:stretch}
  section{display:flex;flex-direction:column;gap:14px;min-width:0;padding:16px;border:1px solid var(--panel-border);border-top:3px solid var(--vehicle);
    border-radius:18px;background:linear-gradient(150deg,var(--wash),#fff 70%)}
  .diesel{--vehicle:#9068d8;--panel-border:#ded2f0;--wash:#f3edff;--forecast:#7047ad;--window:#ece0fa}
  .e10{--vehicle:#2497ef;--panel-border:#cde4f6;--wash:#edf7ff;--forecast:#1769ad;--window:#d8edfc}
  .vehicle{color:#35465d;font-size:13px;font-weight:650;margin:0 0 2px}
  h3{margin:0 0 6px;font-size:19px;line-height:1.2}
  .price{font-variant-numeric:tabular-nums;font-weight:740;font-size:clamp(28px,6cqw,38px);
    line-height:1.18;letter-spacing:-.03em}
  .unit{font-size:.43em;letter-spacing:0;margin-inline-start:.35em}
  p{font-size:13px;line-height:1.45;margin:5px 0;overflow-wrap:anywhere}
  .action{display:inline-block;color:var(--tone);background:var(--badge);border:1px solid var(--badge-border);
    font-weight:700;line-height:1.3;margin:10px 0 5px;padding:4px 8px;border-radius:8px}
  .green{--tone:#12613e;--badge:#e6f4eb;--badge-border:#c0e0cb}
  .yellow{--tone:#775007;--badge:#fff4d6;--badge-border:#ead398}
  .red{--tone:#9a302b;--badge:#fce7e5;--badge-border:#efbbba}
  .neutral{--tone:#243b55;--badge:#e8f0f8;--badge-border:#c8daea}
  .unknown{--tone:#3f4b60;--badge:#eff1f4;--badge-border:#d5dce5}
  .station{font-weight:680}
  .meta{color:#35465d}
  .warning{margin:10px 0;padding:8px 10px;color:#764b10;background:#fff2d6;
    border:1px solid #e8ca85;border-radius:8px;font-weight:620}
  figure{min-width:0;margin:auto 0 0;padding-top:12px;border-top:1px solid #dce1ea}
  figcaption{font-weight:680;font-size:14px;margin:0 0 4px}
  canvas{width:100%;height:218px;display:block}
  .legend[hidden]{display:none}
  .legend{display:flex;flex-wrap:wrap;gap:6px 15px;font-size:12px;margin-top:12px;color:#35465d}
  .legend span::before{content:"";display:inline-block;width:15px;margin-right:5px;vertical-align:middle;border-top:2px solid #087c78}
  .legend .typical::before{border-top:2px dotted #697789}
  .legend .forecast::before{border:0;height:2px;background:repeating-linear-gradient(to right,#7047ad 0 4px,#1769ad 4px 7px,transparent 7px 10px)}
  .legend .best::before{height:8px;background:#d8e3f7;border:1px solid #8e9cbe}
  details{margin-top:16px;border-top:1px solid #dce1ea;padding-top:12px}
  summary{cursor:pointer;color:#34235c;font-size:14px;font-weight:680}
  table{width:100%;margin-top:8px;font-size:12px;border-collapse:collapse;font-variant-numeric:tabular-nums}
  th,td{text-align:left;padding:5px 3px;border-bottom:1px solid #eef0f4;overflow-wrap:anywhere}
  a{color:#34235c;font-weight:620}
  .offers:has(>section:only-child){grid-template-columns:1fr}
  .stations :is(mobile-fuel-stations-card,tankerkoenig-card){display:block;--card-background-color:#fff;--ha-card-background:#fff;--primary-text-color:#17212f;--secondary-text-color:#46566c;--primary-color:#126598;--divider-color:#dbe4ed;--text-primary-color:#fff;color-scheme:light}
  .night .stations :is(mobile-fuel-stations-card,tankerkoenig-card){--card-background-color:#211e18;--ha-card-background:#211e18;--primary-text-color:#fff5e0;--secondary-text-color:#dfcfb4;--primary-color:#ffcb79;--divider-color:#544533;--text-primary-color:#211e18;color-scheme:dark}
  .stations{margin:0;min-width:0;overflow-wrap:anywhere}
  summary{min-height:36px;line-height:1.55;padding:5px 0}
  .night{background:#181714;color:#faf3e6;border-color:#785629}
  .night section{background:#211e18;--panel-border:#644f32;--vehicle:#ffbd59;--forecast:#ffc56c;--window:#544125}
  .night :is(h2,h3,summary,a){color:#ffcb79}
  .night :is(.vehicle,.meta,.legend){color:#dfcfb4}
  .night figure,.night details,.night td,.night th{border-color:#544533}
  .night .legend span:first-child::before{border-color:#60d7c6}
  .night .legend .forecast::before{background:#ffc56c}
  .night .legend .best::before{background:#544125}
  @container(max-width:540px){.offers{grid-template-columns:1fr;gap:12px}section{padding:12px}canvas{height:190px}}
`;

const priceKinds = {
  station: "Stationspreis", maximum: "Höchstpreis", average: "Durchschnitt",
  historical: "Historischer Preis", estimate: "Schätzung",
};
const gradeNames = {
  diesel_generic: "Diesel, Beimischung unbekannt", petrol_generic: "Benzin, Beimischung unbekannt",
  RON95: "Benzin 95, Beimischung unbekannt", RON98: "Benzin 98, Beimischung unbekannt",
  "premium diesel": "Premiumdiesel, Beimischung unbekannt",
};
const diagnosticStatus = {
  ok: "Erreichbar", empty: "Keine passenden Daten", offline: "Offline", disabled: "Deaktiviert",
  waiting: "Noch kein Abruf", rate_limited: "Anbieterlimit", access_denied: "Zugriff abgelehnt",
  format_error: "Datenformat abweichend", missing_key: "Zugang fehlt",
  review_required: "Freigabe ausstehend", position_opt_in_required: "Standortfreigabe fehlt",
  region_required: "Landkreis auswählen", too_large: "Antwort zu groß",
};
const regionNames = new Intl.DisplayNames(["de"], { type: "region" });
const countryName = code => code && /^[A-Z]{2}$/.test(code) ? regionNames.of(code) : "Land unbekannt";
function locationFlag(code) {
  const img = node("img", undefined, "market-flag");
  img.alt = "";
  img.width = 20;
  if (code && /^[A-Z]{2}$/.test(code) && code !== "XC") {
    img.src = "/local/smartcamper-flags/" + code.toLowerCase() + ".png";
    img.addEventListener("error", () => img.remove(), {once:true});
  } else img.hidden = true;
  return img;
}

const marketStyles = `
  .europe-button{margin-top:12px}
  .europe-only{color:#fff3dd;background:#171922;border:1px solid #6f552e}
  .europe-only h2{color:#f4c679}
  .europe-button,.market-dialog button{background:#75521e;color:#fff4db;border:1px solid #b1813f;border-radius:9px;
    min-height:40px;padding:8px 13px;font:inherit;font-weight:650;cursor:pointer}
  .market-dialog{box-sizing:border-box;width:min(760px,calc(100vw - 24px));max-height:86dvh;overflow-y:auto;overflow-x:hidden;
    padding:clamp(12px,3vw,24px);background:#171922;color:#f8eedc;border:1px solid #896336;border-radius:16px;
    font:inherit;line-height:1.45;overflow-wrap:anywhere;box-shadow:0 12px 50px #0009}
  .market-dialog::backdrop{background:#0009}
  .market-dialog h2,.market-dialog h3{color:#f4c679;margin:0 0 7px}
  .market-dialog h3{font-size:1.08rem}
  .market-dialog p{margin:4px 0}
  .market-dialog a{color:#f6cb82}
  .market-dialog :focus-visible,.europe-button:focus-visible{outline:2px solid #ffd487;outline-offset:3px}
  .market-dialog select,.market-dialog input{box-sizing:border-box;min-width:0;width:100%;max-width:100%;
    min-height:38px;background:#222632;color:#fff5e3;border:1px solid #866945;border-radius:7px;padding:6px;font:inherit}
  .market-toolbar,.market-fields{display:flex;flex-wrap:wrap;gap:8px;align-items:end;margin:0 0 9px}
  .market-fields > label{flex:1 1 152px;min-width:0}
  .market-toolbar > label{flex:1 1 150px;min-width:0}
  .market-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:start;gap:8px;margin-bottom:12px}
  .market-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,205px),1fr));gap:8px}
  .market-block,.market-row{min-width:0;border:1px solid #544733;border-radius:10px;padding:10px;background:#22232c}
  .market-row a,.market-row button{display:inline-block;margin:7px 8px 0 0}
  .market-dialog details{border:1px solid #544733;border-radius:10px;margin:12px 0 0;padding:10px;color:inherit}
  .market-dialog summary{cursor:pointer;color:#f4c679;font-weight:650}
  .market-dialog details[open] summary{margin-bottom:8px}
  .market-note{color:#d2c3ad;font-size:.88rem}
  .market-flag{width:20px;height:auto;vertical-align:-2px;margin-inline-end:6px;border-radius:2px}
  .market-price{color:#ffd084;font-size:1.12rem;font-weight:700}
  .market-message{min-height:1.4em}
  @media(max-width:450px){.market-fields > label{flex-basis:100%}}
`;

function button(label, call, cls) {
  const b = node("button", label, cls);
  b.type = "button";
  b.addEventListener("click", call);
  return b;
}

function sourceLink(item) {
  const link = node("a", item.source);
  try {
    const url = new URL(item.source_url);
    if (url.protocol === "https:") link.href = url.origin + url.pathname;
  } catch { /* Older or simulated data may lack a public provider URL. */ }
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  return link;
}

function displayPrice(item) {
  const own = fuelPrice.format(item.amount) + " " + item.currency + "/L";
  return item.currency !== "EUR" && Number.isFinite(item.euro) ? own + " · " + fuelPrice.format(item.euro) + " €/L" : own;
}

function marketRow(item) {
  const row = node("div", undefined, "market-row");
  const place = node("strong");
  place.append(locationFlag(item.country), document.createTextNode(item.name || countryName(item.country)));
  row.append(place,
    node("p", displayPrice(item) + " · " + (gradeNames[item.grade] || item.grade), "market-price"),
    node("p", (priceKinds[item.stale ? "historical" : item.kind] || "Preis") + " · " + fmt(date,item.observed), "market-note"));
  if (item.original_grade !== item.grade) row.append(node("p", item.original_grade, "market-note"));
  if (item.evidence === "publication") row.append(node("p", "Zeit des Landesexports", "market-note"));
  if (item.address) row.append(node("p", item.address));
  if (Number.isFinite(item.distance)) {
    const opening = item.open === true ? "geöffnet" : item.open === false ? "geschlossen" : "Öffnung unbekannt";
    row.append(node("p", decimal.format(item.distance) + " km Luftlinie · " + opening
      + (item.motorway ? " · Autobahn" : ""), "market-note"));
  }
  if (item.opening) row.append(node("p", item.opening, "market-note"));
  if (item.fx_source && item.fx_date) row.append(node("p", "Wechselkurs " + item.fx_source + " · " + fmt(date,item.fx_date), "market-note"));
  row.append(sourceLink(item));
  return row;
}

class FuelMarketDialog {
  constructor(card) {
    this.card = card;
    this.fuel = card.config?.fuel === "e10" ? "e10" : "diesel";
    this.dialog = node("dialog", undefined, "market-dialog");
    this.dialog.setAttribute("aria-label", "Europa-Preise");
    this.body = node("div");
    const header = node("div", undefined, "market-head");
    header.append(node("h2", "Europa-Preise"), button("Schließen", () => this.dialog.close()));
    this.dialog.append(header, this.body);
    this.dialog.addEventListener("close", () => this.dialog.remove());
  }

  show() {
    this.card.shadowRoot.append(this.dialog);
    this.dialog.showModal();
    this.load();
  }

  async load(refresh = false) {
    this.body.replaceChildren(node("p", refresh ? "Preise werden aktualisiert …" : "Preise werden geladen …", "market-message"));
    try {
      this.data = await this.card.ha.callWS({type:"smartcamper_fuel/market", refresh});
      if (this.dialog.open) this.render();
    } catch {
      this.body.replaceChildren(node("p", "Europa-Preise derzeit nicht verfügbar."), button("Erneut versuchen", () => this.load()));
    }
  }

  render() {
    const data = this.data;
    const profile = data.profiles[this.fuel] || {};
    const toolbar = node("div", undefined, "market-toolbar");
    const choose = node("label", "Suchprofil");
    const select = node("select");
    select.setAttribute("aria-label", "Suchprofil");
    for (const {id, name} of fuels) {
      const option = node("option", name);
      option.value = id;
      option.selected = id === this.fuel;
      select.append(option);
    }
    select.addEventListener("change", () => {this.fuel = select.value; this.render();});
    choose.append(select);
    toolbar.append(choose, button("Aktualisieren", () => this.load(true)));
    const region = node("p", profile.valid_location
      ? [countryName(profile.country), "· Suchradius in", (profile.countries || []).map(countryName).join(", ")].join(" ")
      : "Kein bestätigter Standort. Für die Reiseplanung sind Landeswerte verfügbar.", "market-note");
    if (profile.valid_location) region.prepend(locationFlag(profile.country));
    this.body.replaceChildren(toolbar, region);
    if (data.legacy_mode) {
      this.body.append(node("p", "Der bisherige Betriebsmodus ist aktiv."));
      return;
    }
    if (profile.best) {
      this.body.append(node("h3", "Günstigster gemeldeter Preis im Suchradius"), marketRow(profile.best));
    }
    const byCountry = Object.values(profile.by_country || {});
    const nearest = node("div", undefined, "market-grid");
    byCountry.forEach(item => nearest.append(marketRow(item)));
    const gaps = (profile.countries || []).filter(code => !profile.by_country?.[code]);
    this.body.append(this.detail("Stationsvergleich je Land", nearest, byCountry.length > 0));
    if (gaps.length) this.body.append(node("p", "Keine passenden aktuellen Stationspreise: " + gaps.map(countryName).join(", ") + ".", "market-note"));
    this.body.append(this.buildReferences(data.references || [], profile.countries || []));
    this.body.append(this.buildStations(profile, Boolean(data.routing)));
    const providers = node("div", undefined, "market-grid");
    for (const p of Object.values(data.providers || {})) {
      const tile = node("div", undefined, "market-block");
      tile.append(node("strong", p.name), node("p", diagnosticStatus[p.status] || p.status, "market-note"));
      if (p.last_success) tile.append(node("p", "Letzter Abruf " + fmt(date,p.last_success) + " · " + p.records + " Werte", "market-note"));
      if (p.remaining != null) tile.append(node("p", "Restkontingent " + p.remaining, "market-note"));
      if (p.description) tile.append(node("p", p.description, "market-note"));
      providers.append(tile);
    }
    this.body.append(this.detail("Datenquellen und Diagnose", providers));
  }

  detail(title, content, open = false) {
    const group = node("details");
    group.open = open;
    group.append(node("summary", title), content);
    return group;
  }

  buildReferences(rows, nearby) {
    const list = node("div", undefined, "market-grid");
    const control = node("select");
    const comparison = node("select");
    control.setAttribute("aria-label", "Reiseziel");
    comparison.setAttribute("aria-label", "Vergleichsland");
    const label = node("label", "Reiseziel");
    const comparisonLabel = node("label", "Vergleichsland");
    const choices = [...new Set(rows.map(item => item.country))].sort((a,b) => countryName(a).localeCompare(countryName(b),"de"));
    for (const code of ["", ...choices]) {
      const option = node("option", code ? countryName(code) : "Länder im Suchradius");
      option.value = code;
      control.append(option);
      const alternative = option.cloneNode(true);
      if (!code) alternative.textContent = "Kein zusätzliches Land";
      comparison.append(alternative);
    }
    const show = () => {
      const chosen = [...new Set([...(control.value ? [control.value] : nearby), comparison.value])].filter(Boolean);
      const selection = rows.filter(item => chosen.includes(item.country));
      list.replaceChildren(...selection.map(marketRow));
      if (!selection.length) list.append(node("p", "Für diese Auswahl sind keine Landeswerte geladen."));
    };
    control.addEventListener("change", show);
    comparison.addEventListener("change", show);
    const wrapper = node("div");
    label.append(control);
    const toolbar = node("div", undefined, "market-toolbar");
    comparisonLabel.append(comparison);
    toolbar.append(label, comparisonLabel);
    wrapper.append(toolbar, node("p", "Landeswerte zur Orientierung. Höchstpreise, Mittelwerte und Schätzungen werden separat angezeigt.", "market-note"), list);
    show();
    return this.detail("Landespreise und Reisevergleich", wrapper, true);
  }

  buildStations(profile, routing) {
    const body = node("div", undefined, "market-grid");
    const items = profile.rows || [];
    if (!items.length) body.append(node("p", "Keine Stationen für den aktuellen Suchbereich."));
    const calculation = node("div");
    for (const item of items) {
      const row = marketRow(item);
      if (item.location?.length === 2 && item.location.every(Number.isFinite)) {
        const [lat, lon] = item.location;
        const nav = node("a", "Navigation");
        nav.href = "https://www.google.com/maps/dir/?api=1&destination=" + lat + "," + lon;
        nav.target = "_blank"; nav.rel = "noopener noreferrer";
        const map = node("a", "Karte");
        map.href = "https://www.openstreetmap.org/?mlat=" + lat + "&mlon=" + lon + "#map=17/" + lat + "/" + lon;
        map.target = "_blank"; map.rel = "noopener noreferrer";
        row.append(nav, map);
      }
      const exact = this.fuel === "diesel" ? "B7" : "E10";
      if (!item.stale && item.grade === exact && Number.isFinite(item.euro) && item.open !== false) {
        row.append(button("Fahrtkosten vergleichen", () => this.calc(calculation, item, profile, routing)));
      }
      body.append(row);
    }
    const content = node("div");
    content.append(calculation, body);
    return this.detail("Tankstellen, Navigation und Fahrtkosten", content);
  }

  calc(target, item, profile, routing) {
    const wrap = node("div", undefined, "market-block");
    const fields = node("div", undefined, "market-fields");
    const field = (label, placeholder) => {
      const el = node("label", label);
      const input = node("input");
      input.type = "number"; input.step = "any"; input.placeholder = placeholder; input.setAttribute("aria-label", label);
      el.append(input); fields.append(el);
      return input;
    };
    const basis = field("Vergleichspreis (€/L)", "z. B. 1,98");
    const closest = (profile.rows || []).filter(x => x.id !== item.id && x.country === profile.country &&
      x.grade === item.grade && !x.stale && x.open === true && Number.isFinite(x.euro))
      .sort((a,b) => a.distance - b.distance)[0];
    if (closest) basis.value = closest.euro.toFixed(3);
    const km = field("Zusätzliche Straßenkilometer (Hin- und Rückweg)", "Differenz zur Vergleichsfahrt");
    const toll = field("Zusätzliche Maut / Fähre (€)", "0, wenn sicher mautfrei");
    const output = node("p", "", "market-message");
    output.setAttribute("role", "status");
    wrap.append(node("h3", item.name),
      node("p", profile.liters + " L · Verbrauch " + profile.consumption + " L/100 km · Wohnmobilzufahrt ungeprüft", "market-note"), fields);
    if (routing) wrap.append(button("Straßenentfernung abrufen", async () => {
      try {
        const data = await this.card.ha.callWS({type:"smartcamper_fuel/market",fuel:this.fuel,station_id:item.id});
        output.textContent = decimal.format(data.out_km) + " km hin + " + decimal.format(data.back_km)
          + " km zurück. Vergleichsfahrt abziehen; Zufahrt ungeprüft.";
      } catch { output.textContent = "Straßenentfernung derzeit nicht verfügbar."; }
    }));
    wrap.append(button("Nettoersparnis berechnen", async () => {
      if (basis.value === "" || km.value === "") {
        output.textContent = "Vergleichspreis und zusätzliche Straßenkilometer eingeben.";
        return;
      }
      const scenario = {basis:Number(basis.value),extra_km:Number(km.value)};
      if (toll.value !== "") scenario.toll = Number(toll.value);
      try {
        const value = await this.card.ha.callWS({type:"smartcamper_fuel/market",fuel:this.fuel,station_id:item.id,scenario});
        if (!value) throw new Error();
        const savings = value.net == null ? euros.format(value.before_toll) + " vor Maut" : euros.format(value.net) + " netto";
        output.textContent = euros.format(value.gross) + " Preisvorteil · " + euros.format(value.driving_cost)
          + " zusätzliche Fahrtkosten · " + savings + (value.meets_minimum ? " · Mindestvorteil erreicht" : "");
      } catch { output.textContent = "Fahrtkosten konnten mit diesen Angaben nicht berechnet werden."; }
    }), output);
    target.replaceChildren(wrap);
    basis.focus();
  }
}

class SmartcamperFuelCard extends HTMLElement {
  static getConfigElement() { return document.createElement("smartcamper-fuel-editor"); }
  static getStubConfig() { return {type:"custom:smartcamper-fuel-card"}; }
  setConfig(config) {
    this.config = config;
    this.profiles = fuels.filter(f => !config.only || f.id === config.only);
    this.childrenByKey = new Map();
    this.states = null;
    if (this.ha) this.hass = this.ha;
  }

  getCardSize() {
    return 8;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: "auto" };
  }

  connectedCallback() {
    this.resize = new ResizeObserver(() => this.draw());
    this.resize.observe(this);
  }

  disconnectedCallback() {
    this.resize?.disconnect();
  }

  stationStatus(key) {
    if (key === "fixed") {
      const ids = this.config.fixed?.stations || [];
      if (!ids.length) return "";
      const devices = new Set(ids);
      const statuses = Object.entries(this.ha.entities || {}).filter(([id,entry]) =>
        id.startsWith("binary_sensor.") && devices.has(entry.device_id) && entry.platform === "tankerkoenig");
      const closed = new Map();
      for (const [id,entry] of statuses) {
        const state = this.ha.states[id];
        if (state?.state === "off") closed.set(entry.device_id,(state.attributes.friendly_name || id).replace(/\s+Status$/i,"").replace(/\s+None\b/g,""));
      }
      return ids.every(id=>closed.has(id)) ? ids.map(id=>closed.get(id)) : null;
    }
    const a = this.ha.states[this.config[key]?.nearby?.entity]?.attributes;
    if (!a?.station_entities?.length) return "";
    if (a.data_stale || a.last_update_success === false) return "stale";
    const flags = a.station_entities.map(id=>this.ha.states[id]?.attributes?.is_open);
    if (flags.every(x=>x===false)) return "closed";
    return flags.every(x=>x===true) ? "open" : "mixed";
  }

  set hass(hass) {
    this.ha = hass;
    const availability = this.profiles.map(({id}) => {
      const entity = this.config[id]?.nearby?.entity;
      if (!entity) return "unset";
      return this.ha.states[entity] && !["unavailable","unknown"].includes(this.ha.states[entity].state) ? "ready" : "missing";
    }).join(",");
    const mode = JSON.stringify([...this.profiles.map(({id})=>this.stationStatus(id)), this.stationStatus("fixed")]);
    const travelState = this.profiles.map(({id}) => {
      const row = hass.states[this.config[id]?.nearby?.entity];
      return row?.attributes?.active_sources?.nakordoni ? row.last_updated : "";
    }).join(",");
    const changed = this.availability !== availability || mode !== this.mode || travelState !== this.travelState;
    this.travelState = travelState;
    if (changed) this.childrenByKey.clear();
    this.mode = mode;
    this.availability = availability;
    for (const child of this.childrenByKey.values()) child.hass = hass;
    const next = this.profiles.map(({id}) => hass.states[`sensor.smartcamper_fuel_${id}_recommendation`]);
    const notice = tankNotice(hass.states[this.config.level_entity], hass.states[this.config.range_entity]);
    if (!changed && this.notice === notice && this.states?.every((value, i) => value === next[i])) return;
    this.states = next;
    this.notice = notice;
    this.render();
  }

  render() {
    if (!this.shadowRoot) {
      this.attachShadow({ mode: "open" }).append(node("style", styles + marketStyles), node("ha-card"));
    }
    const card = this.shadowRoot.querySelector("ha-card");
    if (this.config?.market_only) {
      card.classList.add("europe-only");
      card.replaceChildren(node("h2", "Tankassistent Europa"),
        button("Europa-Preise öffnen", () => new FuelMarketDialog(this).show(), "europe-button"));
      this.canvases = [];
      return;
    }
    card.className = this.config.dark ? "night" : "";
    const expanded = card.querySelector("details.statistics")?.open ?? false;
    const offers = node("div", undefined, "offers");
    this.canvases = this.profiles.map(({id, name, vehicle}, i) => {
      const entity = this.states[i];
      const a = entity?.attributes ?? {};
      const status = recommendationState(entity?.state, a);
      const section = node("section", undefined, id);
      const overview = node("div");
      overview.append(node("p", (this.config[id]?.vehicle || vehicle) + " · " + (this.config[id]?.center || (id === "diesel" ? "Fahrzeugstandort" : "Heimatstandort")), "vehicle"), node("h3", name));
      const last = a.last_offer;
      const amount = a.price ?? last?.price;
      const price = node("div", amount == null ? "—" : fuelPrice.format(amount), "price");
      if (amount != null) price.append(node("span", "€/L", "unit"));
      const arrow = { steigend: "↑", fallend: "↓", stabil: "→" }[a.trend];
      if (arrow) {
        const trend = node("span", arrow, "unit");
        trend.setAttribute("aria-label", a.trend);
        price.append(trend);
      }
      if (a.price == null && last?.price != null) overview.append(node("p","Zuletzt bestätigter Preis","meta"));
      overview.append(price, node("p", id === "e10" && this.notice && status === "Gelb" ? "Tankreserve beachten" : status === "Grau" && a.quality === "Aktuell" && Number.isFinite(a.forecast) ? "Keine klare Tankempfehlung" : actions[status], `action ${tones[status]}`));
      if (a.station || last?.name) overview.append(node("p", a.station || last.name, "station"));
      const km = a.distance ?? last?.distance;
      if (km != null) overview.append(node("p", `${decimal.format(km)} km · ${a.station ? "geöffnet" : "zuletzt gemeldet"}`, "meta"));
      const showWindow = status === "Gelb" && a.quality === "Aktuell" &&
        Number.isFinite(a.window_start) && Number.isFinite(a.window_end) && a.window_end > a.window_start &&
        a.window_end > Date.now() / 1000 && !(id === "e10" && this.notice);
      if (showWindow) {
        const label = a.confidence === "Niedrig" ? "Unsicheres Tankzeitfenster" : "Günstiges Tankzeitfenster";
        overview.append(node("p", `${label} · ${fmt(date,a.window_start)}–${fmt(time,a.window_end)}`));
        if (a.saving > 0 && a.liters > 0) overview.append(node("p", `Etwa ${euros.format(a.saving)} Ersparnis · ${a.liters} L`));
        if (Number.isFinite(a.range_low) && Number.isFinite(a.range_high)) overview.append(node("p", `Preisbereich ${euros.format(a.range_low)}–${euros.format(a.range_high)}/L`, "meta"));
      }
      overview.append(node("p", id === "e10" && this.notice && status === "Gelb" ? "Wegen der Tankreserve entfällt die Warteempfehlung." : status === "Neutral"
        ? `Der erwartete Vorteil liegt unter ${decimal.format(a.minimum_saving * 100)} ct/L.`
        : a.reason || "Daten werden geladen."));
      if (a.confidence) overview.append(node("p", `Prognosesicherheit · ${a.confidence}`, "meta"));
      const updated = a.price == null ? last?.confirmed ?? a.updated : a.updated;
      if (updated) overview.append(node("p", `${a.price == null && last ? "Letzter gültiger Stand" : "Bestätigt"} · ${fmt(date,updated)}`, "meta"));
      if (id === "e10" && this.notice) overview.append(node("p", this.notice, "warning"));

      const figure = node("figure");
      figure.append(node("figcaption", "Preisverlauf erfasster Stationen · €/L"));
      const canvas = node("canvas");
      canvas.setAttribute("role", "img");
      const accessibilityWindow = a.confidence === "Niedrig" ? "Unsicheres Tankzeitfenster ab " : "Günstiges Tankzeitfenster ab ";
      canvas.setAttribute("aria-label", `Preisverlauf für ${name}. ${showWindow ? accessibilityWindow + fmt(date,a.window_start) : "Kein Prognosefenster"}.`);
      const now = Date.now() / 1000;
      const hasData = [a.actual, a.typical, a.future].some(points =>
        points?.some(([t,v]) => t >= now - 86400 && t <= now + (a.future?.length ? 86400 : 0) && Number.isFinite(v)));
      if (hasData) figure.append(canvas);
      else figure.replaceChildren(node("p","Noch kein auswertbarer Preisverlauf.","meta"));
      section.append(overview);
      const local = this.config[id]?.nearby;
      if (local) {
        section.append(this.stationList(id, local, "Tankstellen am Fahrzeug"));
        const status = this.ha.states[local.entity]?.attributes?.active_sources?.nakordoni;
        if (status && this.ha.callWS) section.append(this.travelList(local.entity,status));
      }
      section.append(figure);
      if (this.ha?.callWS) section.append(button("Europa · " + name, () => {
        const dialog = new FuelMarketDialog(this);
        dialog.fuel = id;
        dialog.show();
      }, "europe-button"));
      offers.append(section);
      return [canvas, showWindow ? a : {...a, window_start:null, window_end:null}];
    });

    const legend = node("div", undefined, "legend");
    [["Beobachtet", ""], ["Historischer Vergleich", "typical"], ["Prognose", "forecast"], ["Tankzeitfenster", "best"]]
      .filter(([, cls]) => cls !== "best" || this.canvases.some(([, a]) => a.window_start != null))
      .forEach(([label, cls]) => legend.append(node("span", label, cls)));
    if (!offers.querySelector("canvas")) legend.hidden = true;
    card.replaceChildren(node("h2", "SmartCamper Tankassistent"), offers, legend, this.details(expanded));
    if (this.config.fixed) card.append(this.stationList("fixed", this.config.fixed, "Tankstellen der Heimatregion"));
    this.draw();
  }

  travelList(entity,status) {
    const box = node("div",undefined,"stations");
    const note = value => box.replaceChildren(node("p",value,"meta"));
    if (!["ok","cache"].includes(status)) {
      const messages = {quota:"Kontingent ausgeschöpft",market_unavailable:"Kein freigegebenes Reiseland im Suchkreis",
        empty:"Keine passenden Reiseangebote",cooldown:"Wartezeit vor der nächsten Abfrage",
        ProviderAuthError:"API-Key prüfen"};
      note("NaKordoni · " + (messages[status] || "Abruf nicht verfügbar"));
      return box;
    }
    note("Reiseangebote werden geladen …");
    this.ha.callWS({type:"mobile_fuel_stations/travel",entity}).then(({rows,ttl}) => {
      if (!box.isConnected) return;
      if (!rows.length || ttl <= 0) return note("Keine gültigen Reiseangebote von NaKordoni.");
      box.replaceChildren(node("h3","Reiseangebote"),
        node("p","Verzögerte Meldungen · Öffnung unbekannt · ohne Tankempfehlung","meta"));
      for (const row of rows) {
        box.append(node("p",[row.country,row.name,row.street,row.place].filter(Boolean).join(" · "),"station"),
          node("p",row.fuel.toUpperCase()+" · "+fuelPrice.format(row.price)+" "+row.currency+"/L · "+
            decimal.format(row.distance)+" km · Stand "+fmt(date,row.observed)));
      }
      const source = node("a","Data by nakordoni.eu");
      source.href = "https://nakordoni.eu/";
      source.target = "_blank";
      box.append(source);
      setTimeout(()=>note("Reiseangebote abgelaufen."),Math.min(ttl,900)*1000);
    }).catch(()=>note("NaKordoni · Reiseangebote konnten nicht geladen werden."));
    return box;
  }

  stationList(key, config, title) {
    const group = node("details", undefined, "stations");
    group.append(node("summary", title));
    const mount = () => {
      if (!group.open || group.childElementCount > 1) return;
      if (key !== "fixed" && config.entity && (!this.ha.states[config.entity] ||
          ["unavailable","unknown"].includes(this.ha.states[config.entity].state))) {
        group.append(node("p","Umkreissuche nicht verfügbar. Bitte den Status von Mobile Fuel Stations prüfen.","meta"));
        return;
      }
      const status = this.stationStatus(key);
      if (key === "fixed" && Array.isArray(status)) {
        const list = node("div");
        list.append(node("p","Alle "+status.length+" Heimatstationen sind geschlossen.","meta"));
        for (const name of status) list.append(node("p",name));
        group.append(list);
        return;
      }
      const limited = ["closed","mixed","stale"].includes(status);
      const tag = key === "fixed" ? "tankerkoenig-card" : "mobile-fuel-stations-card";
      const attach = () => {
        if (!group.open || !group.isConnected) return;
        try {
          let child = this.childrenByKey.get(key);
          if (!child) {
            child = document.createElement(tag);
            const options = {...config};
            if (key === "fixed") options.hide_unavailable_stations = false;
            if (limited) {
              options.show_badges = false;
              options.show_status = true;
              options.custom_layout = "configured_list";
              if (options.display_mode === "compact") options.display_mode = "detailed";
            }
            child.setConfig(options);
            this.childrenByKey.set(key, child);
          }
          child.hass = this.ha;
          const note = status === "closed" ? "Alle gelisteten Stationen sind geschlossen. Angezeigt werden die zuletzt gemeldeten Preise."
            : status === "stale" ? "Letzte Meldung ohne aktuelle Bestätigung." : "";
          group.replaceChildren(group.firstElementChild, ...(note ? [node("p",note,"meta")] : []), child);
        } catch {
          group.append(node("p", "Tankstellenkarte konnte nicht geladen werden."));
        }
      };
      if (customElements.get(tag)) attach();
      else {
        group.append(node("p", "Karte wird geladen. Falls sie fehlt, Dashboard-Ressourcen prüfen."));
        customElements.whenDefined(tag).then(attach);
      }
    };
    group.open = this.openLists?.has(key) || false;
    group.addEventListener("toggle", () => {
      this.openLists ??= new Set();
      if (group.open) this.openLists.add(key);
      else this.openLists.delete(key);
      mount();
    });
    if (group.open) Promise.resolve().then(mount);
    return group;
  }

  details(expanded) {
    const details = node("details");
    details.className = "statistics";
    details.open = expanded;
    details.append(node("summary", "Preisstatistik und Einstellungen"));
    const table = node("table");
    const incomplete = new Set();
    const head = node("tr");
    ["Kraftstoff", "Zeitraum", "Minimum", "Median", "Maximum"].forEach(label => head.append(node("th", label)));
    table.append(head);
    this.profiles.forEach(({name}, i) => {
      const a = this.states[i]?.attributes ?? {};
      for (const days of [1, 7, 14, 30, 90]) {
        const row = a.stats?.[days];
        if (!row || (days >= 14 && row.days < days)) {
          if (days >= 14) incomplete.add(days);
          continue;
        }
        const tr = node("tr");
        [name, days === 1 ? "24 Std." : `${days} Tage`, row.min, row.median, row.max]
          .forEach(value => tr.append(node("td", typeof value === "number" ? fuelPrice.format(value) : value)));
        table.append(tr);
      }
      if (a.liters) details.append(node("p", `${name} · ${a.liters} Liter · Mindestvorteil ${decimal.format(a.minimum_saving * 100)} ct/L`));
    });
    if (table.childElementCount > 1) details.append(table);
    else details.append(node("p","Noch keine Preisstatistik für die ausgewählten Profile.","meta"));
    if (table.childElementCount > 1 && incomplete.size) {
      const durations = [...incomplete].sort((a, b) => a - b).join(" / ");
      details.append(node("p", `Für ${durations} Tage wird die Historie noch aufgebaut.`, "meta"));
    }
    const settings = node("a", "Tankmenge und Mindestvorteil ändern");
    settings.href = "/config/integrations/integration/smartcamper_fuel";
    const line = node("p");
    line.append(settings);
    details.append(line);
    return details;
  }

  draw() {
    this.canvases?.forEach(([canvas, a]) => {
      if (!canvas.isConnected) return;
      const w = canvas.clientWidth;
      const h = canvas.clientHeight;
      if (!w || !h) return;
      const style = getComputedStyle(canvas);
      const ratio = window.devicePixelRatio || 1;
      canvas.width = w * ratio;
      canvas.height = h * ratio;
      const ctx = canvas.getContext("2d");
      ctx.scale(ratio, ratio);
      const ink = this.config.dark ? "#eedfc6" : "#35465d";
      ctx.font = "12px system-ui";
      ctx.fillStyle = ink;
      const now = Date.now() / 1000;
      const start = now - 86400;
      const end = now + (a.future?.length ? 86400 : 0);
      const series = [
        [a.actual, this.config.dark ? "#60d7c6" : "#087c78", [], 2.5],
        [a.typical, "#697789", [2, 4], 1.6],
        [a.future, style.getPropertyValue("--forecast").trim(), [7, 4], 2.3],
      ].map(([points, ...line]) => [(points ?? []).filter(([t, v]) => t >= start && t <= end && Number.isFinite(v)), ...line]);
      const values = series.flatMap(([points]) => points.map(([, v]) => v));
      if (!values.length) {
        ctx.fillText("Noch kein auswertbarer Verlauf", 0, 30);
        return;
      }
      const low = Math.min(...values) - .01;
      const high = Math.max(...values) + .01;
      const left = 43;
      const right = w - 24;
      const top = 24;
      const bottom = h - 26;
      const x = t => left + (t - start) / (end - start) * (right - left);
      const y = v => top + (high - v) / (high - low) * (bottom - top);
      if (a.window_start != null && a.window_end > start && a.window_start < end) {
        const from = x(Math.max(start, a.window_start));
        const to = x(Math.min(end, a.window_end));
        ctx.fillStyle = style.getPropertyValue("--window").trim();
        ctx.fillRect(from, top, to - from, bottom - top);
      }
      for (let i = 0; i <= 4; i++) {
        const value = low + (high - low) * i / 4;
        ctx.strokeStyle = this.config.dark ? "#524938" : "#dce3ed";
        ctx.beginPath();
        ctx.moveTo(left, y(value));
        ctx.lineTo(right, y(value));
        ctx.stroke();
        ctx.fillStyle = ink;
        ctx.fillText(axisPrice.format(value), 1, y(value) + 4);
      }
      ctx.fillStyle = ink;
      ctx.textAlign = "center";
      const intervals = w >= 315 ? 4 : 2;
      for (let i = 0; i <= intervals; i++) {
        const timestamp = start + (end - start) * i / intervals;
        const edge = i === 0 || i === intervals;
        ctx.textAlign = i === 0 ? "left" : i === intervals ? "right" : "center";
        ctx.fillText(fmt(edge ? axisTime : time, timestamp), x(timestamp), h - 6);
      }
      for (const [points, color, dash, width] of series) {
        ctx.beginPath();
        ctx.strokeStyle = color;
        ctx.lineWidth = width;
        ctx.setLineDash(dash);
        let last;
        for (const [t, v] of points) {
          if (last == null || t - last > 1800) ctx.moveTo(x(t), y(v));
          else ctx.lineTo(x(t), y(v));
          last = t;
        }
        ctx.stroke();
      }
      ctx.setLineDash([3, 3]);
      ctx.strokeStyle = ink;
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(x(now), top);
      ctx.lineTo(x(now), bottom);
      ctx.stroke();
      ctx.textAlign = "center";
      ctx.fillText("Jetzt", x(now), 15);
    });
  }
}
customElements.define("smartcamper-fuel-card", SmartcamperFuelCard);
class SmartcamperFuelEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode:"open"});
  }

  set hass(value) {
    this.ha = value;
    for (const refresh of this.refreshers || []) refresh();
  }

  setConfig(config) {
    if (JSON.stringify(this.config) === JSON.stringify(config)) return;
    this.config = config;
    this.render();
  }

  update(patch, rebuild = false) {
    this.config = {...this.config, ...patch};
    if (rebuild) this.render();
    this.dispatchEvent(new CustomEvent("config-changed", {
      bubbles:true, composed:true, detail:{config:this.config}
    }));
  }

  render() {
    const root = this.shadowRoot;
    this.refreshers = [];
    root.replaceChildren(node("style", `
      :host{display:block;color:var(--primary-text-color);overflow-wrap:anywhere}
      label,details{display:block;margin:12px 0}
      select,input:not([type=checkbox]){display:block;width:100%;margin-top:5px;padding:10px;box-sizing:border-box;
        border:1px solid var(--divider-color,#999);border-radius:8px;font:inherit;background:var(--card-background-color);color:inherit}
      input[type=checkbox]{width:20px;height:20px;vertical-align:middle}
      summary{cursor:pointer;font-weight:600;line-height:1.5;padding:10px 0}
      details{border-top:1px solid var(--divider-color,#999)}
      p{font-size:.9em;color:var(--secondary-text-color)}
    `));
    const profiles = node("select");
    for (const [value,name] of [["both","Beide Fahrzeuge"],["diesel","Nur Diesel"],["e10","Nur Super E10"]]) {
      const o = node("option",name);
      o.value = value;
      profiles.append(o);
    }
    profiles.value = this.config.only || "both";
    profiles.onchange = () => this.update({only:profiles.value === "both" ? undefined : profiles.value},true);
    const label = node("label","Anzeige");
    label.append(profiles);
    const dark = node("input");
    dark.type = "checkbox";
    dark.checked = !!this.config.dark;
    dark.onchange = () => this.update({dark:dark.checked});
    const theme = node("label");
    theme.append(dark, node("span"," Dunkle Wohnmobilansicht"));
    root.append(label,theme);
    const field = (parent,title,value,save) => {
      const label = node("label",title);
      const input = node("input");
      input.value = value || "";
      input.onchange = () => save(input.value.trim());
      label.append(input);
      parent.append(label);
    };
    for (const {id,name,vehicle} of fuels) {
      if (this.config.only && this.config.only !== id) continue;
      const panel = node("details");
      panel.open = !!this.config.only;
      panel.append(node("summary",name + " · Fahrzeug und Tankstellen"));
      const change = patch => this.update({[id]:{...this.config[id],...patch}});
      field(panel,"Fahrzeug",this.config[id]?.vehicle || vehicle,vehicle => change({vehicle}));
      field(panel,"Beschriftung des Suchorts",this.config[id]?.center,center => change({center}));
      panel.append(node("p","Der tatsächliche Suchort wird in der Integration festgelegt."));
      const options = this.config[id]?.nearby || {};
      const save = (key,value) => change({nearby:{...this.config[id]?.nearby,type:"custom:mobile-fuel-stations-card",[key]:value}});
      const group = title => {
        const box = node("details");
        box.append(node("summary",title));
        panel.append(box);
        return box;
      };
      const select = (parent,title,key,values,defaultValue) => {
        const label = node("label",title);
        const input = node("select");
        for (const [value,name] of Object.entries(values)) {
          const option = node("option",name);
          option.value = value;
          input.append(option);
        }
        input.value = options[key] ?? defaultValue;
        input.onchange = () => save(key,input.value);
        label.append(input);
        parent.append(label);
        return input;
      };
      const checks = (parent,labels) => {
        for (const [key,label] of Object.entries(labels)) {
          const row = node("label");
          const input = node("input");
          input.type = "checkbox";
          input.checked = options[key] !== false;
          input.onchange = () => save(key,input.checked);
          row.append(input,node("span"," "+label));
          parent.append(row);
        }
      };
      const sensor = select(panel,"Tankstellenübersicht","entity",{},"");
      const sensorName = node("p");
      panel.append(sensorName);
      let signature;
      const sync = () => {
        const current = this.config[id]?.nearby?.entity || "";
        const choices = new Map([["","Bitte auswählen"]]);
        for (const [key,state] of Object.entries(this.ha?.states || {})) {
          const a = state.attributes || {};
          if (!Array.isArray(a.station_entities) && key !== current) continue;
          const source = this.ha?.states[a.location_entity]?.attributes?.friendly_name;
          const label = source || a.friendly_name || key;
          choices.set(key,label + (a.fuel_types?.length ? " · " + a.fuel_types.join(", ").toUpperCase() : ""));
        }
        if (current && !choices.has(current)) choices.set(current,current+" (nicht verfügbar)");
        const next = JSON.stringify([current,...choices]);
        if (signature === next) return;
        signature = next;
        sensor.replaceChildren();
        for (const [value,name] of choices) {
          const item = node("option",name);
          item.value = value;
          item.selected = current === value;
          sensor.append(item);
        }
        sensor.value = current;
        sensorName.textContent = current;
      };
      sensor.onchange = () => {save("entity",sensor.value); sync();};
      this.refreshers.push(sync);
      sync();
      select(panel,"Darstellung","display_mode",{compact:"Kompakt",detailed:"Detailliert",custom:"Individuell"},"detailed");
      const layout = group("Layout und Sortierung");
      layout.append(node("p","Die individuellen Optionen gelten für die Darstellung „Individuell“."));
      select(layout,"Layout","custom_layout",{list:"Liste",highlights_list:"Kacheln und Liste",configured_list:"Angepasste Liste"},"list");
      select(layout,"Sortieren nach","sort_mode",{distance:"Entfernung",price:"Preis"},"distance");
      select(layout,"Kraftstoff für Preissortierung","sort_fuel",{diesel:"Diesel",e10:"E10",e5:"E5"},id);
      field(layout,"Sichtbare Tankstellen (0 für alle)",String(options.visible_station_count || 0),v=>save("visible_station_count",Math.max(0,parseInt(v,10)||0)));
      select(layout,"Namenslänge","name_mode",{full:"Vollständig",short:"Kurz"},"full");
      select(layout,"Zeilenabstand","density",{normal:"Normal",compact:"Kompakt"},"normal");
      const header = group("Kopfbereich und Aktualisierung");
      field(header,"Kartentitel",options.title,v=>save("title",v));
      checks(header,{show_title:"Titel",show_station_count:"Anzahl",show_radius:"Radius",show_fuel_type:"Kraftstoff",show_last_updated:"Letzte Aktualisierung",show_provider:"Datenquelle",show_fetch_mode:"Abrufmodus",show_diagnostics:"Diagnose",show_refresh:"Aktualisieren"});
      const fields = group("Tankstellen und Preise");
      checks(fields,{show_brand_logos:"Markenlogos",show_name:"Name",show_address:"Adresse",show_status:"Öffnungsstatus",show_distance:"Entfernung",show_prices:"Preise",show_fuel_labels:"Kraftstoffbezeichnungen",show_provider_row:"Quelle je Station",show_badges:"Nächste und günstigste Station",show_dividers:"Trennlinien"});
      field(fields,"Pfad zu Markenlogos",options.logo_path,v=>save("logo_path",v));
      const nav = group("Navigation");
      checks(nav,{navigation:"Navigation anzeigen"});
      select(nav,"Navigation mit","navigation_provider",{auto:"Automatisch",apple:"Apple Karten",google:"Google Maps",waze:"Waze"},"auto");
      root.append(panel);
    }
    if (this.config.only !== "diesel") {
      const reserve = node("details");
      reserve.append(node("summary","Tankreserve · Super E10"));
      field(reserve,"Füllstandssensor (%)",this.config.level_entity,level_entity => this.update({level_entity}));
      field(reserve,"Reichweitensensor (km)",this.config.range_entity,range_entity => this.update({range_entity}));
      root.append(reserve);
    }
  }
}
customElements.define("smartcamper-fuel-editor",SmartcamperFuelEditor);
window.customCards ??= [];
if (!window.customCards.some(card => card.type === "smartcamper-fuel-card")) {
  window.customCards.push({type:"smartcamper-fuel-card",name:"Tankassistent",description:"Fahrzeugpreise, Verlauf und Europa-Vergleich"});
}

