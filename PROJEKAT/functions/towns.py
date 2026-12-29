import math
import unicodedata

CYRILLIC_TO_LATIN = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ђ": "dj", "е": "e", "ж": "z",
    "з": "z", "и": "i", "ј": "j", "к": "k", "л": "l", "љ": "lj", "м": "m", "н": "n",
    "њ": "nj", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "ћ": "c", "у": "u",
    "ф": "f", "х": "h", "ц": "c", "ч": "c", "џ": "dz", "ш": "s", "đ": "dj",
}

NOISE_WORDS = ("urban municipality", "municipality", "gradska opstina")

TOWN_ALIASES = {"belgrade": "beograd", "belgrad": "beograd"}

CITY_PARTS = {
    "novi beograd": "beograd", "zemun": "beograd", "cukarica": "beograd", "palilula": "beograd",
    "stari grad": "beograd", "vracar": "beograd", "savski venac": "beograd", "zvezdara": "beograd",
    "vozdovac": "beograd", "rakovica": "beograd", "crveni krst": "nis", "medijana": "nis",
}

TOWN_COORDINATES = {
    "Beograd": (44.8125, 20.4612), "Novi Sad": (45.2551, 19.8452), "Niš": (43.3209, 21.8958),
    "Kragujevac": (44.0128, 20.9114), "Subotica": (46.1005, 19.6651), "Zrenjanin": (45.3816, 20.3861),
    "Pančevo": (44.8708, 20.6403), "Čačak": (43.8914, 20.3497), "Kraljevo": (43.7234, 20.6870),
    "Novi Pazar": (43.1367, 20.5122), "Smederevo": (44.6628, 20.9300), "Leskovac": (42.9981, 21.9461),
    "Užice": (43.8586, 19.8488), "Valjevo": (44.2751, 19.8982), "Kruševac": (43.5800, 21.3339),
    "Vranje": (42.5514, 21.9003), "Šabac": (44.7489, 19.6908), "Sombor": (45.7742, 19.1122),
    "Požarevac": (44.6213, 21.1878), "Pirot": (43.1531, 22.5861), "Zaječar": (43.9036, 22.2647),
    "Kikinda": (45.8297, 20.4653), "Sremska Mitrovica": (44.9764, 19.6122), "Jagodina": (43.9771, 21.2612),
    "Vršac": (45.1167, 21.3036), "Bor": (44.0749, 22.0959), "Ruma": (45.0081, 19.8222),
    "Prokuplje": (43.2342, 21.5881), "Loznica": (44.5338, 19.2238), "Kladovo": (44.6069, 22.6136),
    "Negotin": (44.2264, 22.5308), "Inđija": (45.0482, 20.0816), "Stara Pazova": (44.9850, 20.1608),
    "Pećinci": (44.9089, 19.9664), "Šid": (45.1283, 19.2264), "Vrbas": (45.5714, 19.6408),
    "Bačka Topola": (45.8152, 19.6318), "Bečej": (45.6163, 20.0333), "Senta": (45.9275, 20.0772),
    "Aranđelovac": (44.3069, 20.5600), "Mladenovac": (44.4367, 20.6936), "Lazarevac": (44.3853, 20.2557),
    "Obrenovac": (44.6564, 20.2003), "Smederevska Palanka": (44.3655, 20.9587), "Paraćin": (43.8608, 21.4078),
    "Ćuprija": (43.9275, 21.3700), "Gornji Milanovac": (44.0260, 20.4615), "Požega": (43.8459, 20.0368),
    "Bajina Bašta": (43.9708, 19.5675), "Prijepolje": (43.3903, 19.6487), "Aleksinac": (43.5417, 21.7078),
    "Svrljig": (43.4133, 22.1244), "Bela Palanka": (43.2178, 22.3136), "Dimitrovgrad": (43.0167, 22.7833),
    "Trstenik": (43.6169, 21.0025), "Vrnjačka Banja": (43.6236, 20.8936), "Raška": (43.2856, 20.6114),
    "Aleksandrovac": (43.4594, 21.0472), "Ivanjica": (43.5811, 20.2297), "Knjaževac": (43.5664, 22.2570),
    "Zlatibor": (43.7297, 19.7006), "Kopaonik": (43.2856, 20.8114),
}

MAX_DISTANCE_KM = 30


def clean_town(text):
    text = (text or "").strip().lower()
    text = "".join(CYRILLIC_TO_LATIN.get(c, c) for c in text)
    text = "".join(char for char in unicodedata.normalize("NFKD", text) if not unicodedata.combining(char))
    for word in NOISE_WORDS:
        text = text.replace(word, "")
    text = " ".join(text.split())
    return TOWN_ALIASES.get(text, text)


def normalize_town(text):
    town = clean_town(text)
    return CITY_PARTS.get(town, town)


def distance_km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(math.radians, (lat1, lon1, lat2, lon2))
    a = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))


def nearest_town(latitude, longitude):
    distances = {name: distance_km(latitude, longitude, *point) for name, point in TOWN_COORDINATES.items()}
    name = min(distances, key=distances.get)
    return name if distances[name] <= MAX_DISTANCE_KM else None


def town_name(address):
    return (address.get("Town") or "").strip() or nearest_town(address["Latitude"], address["Longitude"])


def town_from_address(address):
    town = clean_town(address.get("Town"))
    if not town or town in CITY_PARTS:
        town = nearest_town(address["Latitude"], address["Longitude"]) or town
    return normalize_town(town)
