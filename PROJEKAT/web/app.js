const API_URL = new URLSearchParams(location.search).get("api");
const SERBIA_CENTER = [44.0165, 21.0059];

const status = document.querySelector("#status");

const map = L.map("map").setView(SERBIA_CENTER, 7);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);
const markers = L.layerGroup().addTo(map);

const orNA = (value) => (String(value ?? "").trim() === "" ? "N/A" : value);

const popupFor = (charger) => {
  const doc = document.createElement("div");
  const rows = [
    ["Naziv", orNA(charger.title)],
    ["Adresa", orNA(charger.addressLine1)],
    ["Grad", `${orNA(charger.townName)}, ${orNA(charger.postcode)}`],
    ["Broj priključaka", orNA(charger.numberOfPoints)],
    ["Verifikovan", charger.isRecentlyVerified == undefined ? "N/A" : charger.isRecentlyVerified ? "Da" : "Ne"],
    ["ID", orNA(charger.chargerId)],
  ];

  for (const [label, value] of rows) {
    const p = document.createElement("div");
    p.textContent = `${label}: ${value}`;
    doc.append(p);
  }

  return doc;
};

const showChargers = (data) => {
  markers.clearLayers();
  for (const charger of data.chargers) {
    L.marker([charger.latitude, charger.longitude]).bindPopup(popupFor(charger)).addTo(markers);
  }
  if (data.chargers.length > 0) {
    map.fitBounds(data.chargers.map((charger) => [charger.latitude, charger.longitude]), { padding: [40, 40] });
  }
  status.textContent = `Prikazano ${data.chargers.length} punjača`;

};

const loadChargers = async (path) => {
  status.textContent = "Učitavanje...";
  const response = await fetch(`${API_URL}${path}`);
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error);
  }
  showChargers(data);

};

const showError = (error) => {
  status.textContent = `Greška: ${error.message}. Detalji su u konzoli browsera.`;
};

document.querySelector("#search").addEventListener("submit", (event) => {
  event.preventDefault();
  const town = document.querySelector("#town").value;
  loadChargers(`/chargers?${new URLSearchParams({ town })}`).catch(showError);
});

document.querySelector("#all").addEventListener("click", () => {
  loadChargers("/chargers/all").catch(showError);
});

if (!API_URL) {
  status.textContent = "Dodaj ?api=<URL iz npm run url> na kraj adrese stranice.";
}
