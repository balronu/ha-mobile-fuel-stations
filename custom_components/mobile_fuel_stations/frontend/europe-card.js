class MobileFuelEurope extends HTMLElement {
  setConfig(config) {
    if (!config.location) throw new Error("Standort-Entität fehlt");
    this.config = config;
    this.serial = (this.serial || 0) + 1;
    this.replaceChildren();
    const card = document.createElement("ha-card");
    card.style.cssText = "padding:16px;overflow-wrap:anywhere;line-height:1.55";
    this.append(card);
    const button = document.createElement("button");
    button.textContent = "Europa · " + (config.grade || "B7") + " abrufen";
    button.style.cssText = "background:var(--primary-color);color:var(--text-primary-color);border:0;border-radius:12px;padding:12px;font:inherit";
    const list = document.createElement("section");
    card.append(button, list);
    button.onclick = async () => {
      const serial = ++this.serial;
      button.disabled = true;
      list.textContent = "Preise werden geprüft …";
      const line = (value, tag = "div") => {
        const node = document.createElement(tag);
        node.textContent = value;
        list.append(node);
      };
      const price = r => Number(r.amount).toLocaleString("de-DE", {minimumFractionDigits:3}) + " " + r.currency + "/l";
      const stamp = r => new Date(r.observed * 1000).toLocaleString("de-DE");
      try {
        const data = await this.h.callWS({type:"mobile_fuel_stations/europe",
          location:config.location, grade:config.grade || "B7", radius:config.radius ?? 15,
          county:config.county || "", providers:config.providers});
        if (serial !== this.serial) return;
        list.replaceChildren();
        if (!data.valid) return line("Standort fehlt oder ist veraltet.");
        line("Stationspreise · " + data.countries.join(" / "), "h3");
        if (!data.rows.length) line("Keine passenden Stationspreise.");
        for (const r of data.rows) {
          line([r.country, r.name, r.distance.toFixed(1) + " km Luftlinie", r.grade, price(r),
            r.stale ? "veraltet" : "", r.open === false ? "geschlossen" : r.open == null ? "Öffnung unbekannt" : "offen",
            r.source, stamp(r)].filter(Boolean).join(" · "));
        }
        line("Landesreferenzen", "h3");
        if (!data.references.length) line("Keine Referenz verfügbar.");
        for (const r of data.references) line([r.country, r.price_basis, r.original_grade,
          price(r), r.stale ? "veraltet" : "", r.source, stamp(r)].filter(Boolean).join(" · "));
        line("Quellen", "h3");
        for (const [k,v] of Object.entries(data.sources)) line(k + " · " + v);
        line("Momentaufnahme · " + new Date(data.generated * 1000).toLocaleString("de-DE"));
        clearTimeout(this.timer);
        this.timer = setTimeout(() => { if (serial === this.serial) list.textContent = "Bitte neu abrufen."; }, 240000);
      } catch (e) {
        list.textContent = e.message || "Abfrage fehlgeschlagen";
      } finally { button.disabled = false; }
    };
  }
  set hass(value) { this.h = value; }
  disconnectedCallback() { clearTimeout(this.timer); this.serial++; this.querySelector("section")?.replaceChildren(); }
}
if (!customElements.get("mobile-fuel-europe")) customElements.define("mobile-fuel-europe", MobileFuelEurope);
