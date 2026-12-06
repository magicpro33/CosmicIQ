"""Cities for a birth moment. A city center is close enough for the moon, and for the rising sign except on a cusp."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Place:
    id: str
    city: str
    region: str
    lat: float
    lon: float
    timezone: str

    @property
    def label(self) -> str:
        return f"{self.city}, {self.region}"


def _place(id_: str, city: str, region: str, lat: float, lon: float, timezone: str) -> Place:
    return Place(id_, city, region, lat, lon, timezone)


_ROWS: tuple[Place, ...] = (
    _place("new-york", "New York", "USA", 40.7128, -74.0060, "America/New_York"),
    _place("boston", "Boston", "USA", 42.3601, -71.0589, "America/New_York"),
    _place("philadelphia", "Philadelphia", "USA", 39.9526, -75.1652, "America/New_York"),
    _place("washington", "Washington", "USA", 38.9072, -77.0369, "America/New_York"),
    _place("miami", "Miami", "USA", 25.7617, -80.1918, "America/New_York"),
    _place("atlanta", "Atlanta", "USA", 33.7490, -84.3880, "America/New_York"),
    _place("charlotte", "Charlotte", "USA", 35.2271, -80.8431, "America/New_York"),
    _place("detroit", "Detroit", "USA", 42.3314, -83.0458, "America/Detroit"),
    _place("chicago", "Chicago", "USA", 41.8781, -87.6298, "America/Chicago"),
    _place("houston", "Houston", "USA", 29.7604, -95.3698, "America/Chicago"),
    _place("dallas", "Dallas", "USA", 32.7767, -96.7970, "America/Chicago"),
    _place("austin", "Austin", "USA", 30.2672, -97.7431, "America/Chicago"),
    _place("san-antonio", "San Antonio", "USA", 29.4241, -98.4936, "America/Chicago"),
    _place("minneapolis", "Minneapolis", "USA", 44.9778, -93.2650, "America/Chicago"),
    _place("new-orleans", "New Orleans", "USA", 29.9511, -90.0715, "America/Chicago"),
    _place("nashville", "Nashville", "USA", 36.1627, -86.7816, "America/Chicago"),
    _place("kansas-city", "Kansas City", "USA", 39.0997, -94.5786, "America/Chicago"),
    _place("denver", "Denver", "USA", 39.7392, -104.9903, "America/Denver"),
    _place("albuquerque", "Albuquerque", "USA", 35.0844, -106.6504, "America/Denver"),
    _place("phoenix", "Phoenix", "USA", 33.4484, -112.0740, "America/Phoenix"),
    _place("salt-lake", "Salt Lake City", "USA", 40.7608, -111.8910, "America/Denver"),
    _place("los-angeles", "Los Angeles", "USA", 34.0522, -118.2437, "America/Los_Angeles"),
    _place("san-diego", "San Diego", "USA", 32.7157, -117.1611, "America/Los_Angeles"),
    _place("san-jose", "San Jose", "USA", 37.3382, -121.8863, "America/Los_Angeles"),
    _place("seattle", "Seattle", "USA", 47.6062, -122.3321, "America/Los_Angeles"),
    _place("portland", "Portland", "USA", 45.5152, -122.6784, "America/Los_Angeles"),
    _place("las-vegas", "Las Vegas", "USA", 36.1699, -115.1398, "America/Los_Angeles"),
    _place("anchorage", "Anchorage", "USA", 61.2181, -149.9003, "America/Anchorage"),
    _place("honolulu", "Honolulu", "USA", 21.3069, -157.8583, "Pacific/Honolulu"),
    _place("san-juan", "San Juan", "Puerto Rico", 18.4655, -66.1057, "America/Puerto_Rico"),
    _place("toronto", "Toronto", "Canada", 43.6532, -79.3832, "America/Toronto"),
    _place("montreal", "Montreal", "Canada", 45.5017, -73.5673, "America/Toronto"),
    _place("ottawa", "Ottawa", "Canada", 45.4215, -75.6972, "America/Toronto"),
    _place("vancouver", "Vancouver", "Canada", 49.2827, -123.1207, "America/Vancouver"),
    _place("calgary", "Calgary", "Canada", 51.0447, -114.0719, "America/Edmonton"),
    _place("winnipeg", "Winnipeg", "Canada", 49.8954, -97.1384, "America/Winnipeg"),
    _place("mexico-city", "Mexico City", "Mexico", 19.4326, -99.1332, "America/Mexico_City"),
    _place("guadalajara", "Guadalajara", "Mexico", 20.6597, -103.3496, "America/Mexico_City"),
    _place("havana", "Havana", "Cuba", 23.1136, -82.3666, "America/Havana"),
    _place("kingston", "Kingston", "Jamaica", 17.9714, -76.7936, "America/Jamaica"),
    _place("bogota", "Bogota", "Colombia", 4.7110, -74.0721, "America/Bogota"),
    _place("lima", "Lima", "Peru", -12.0464, -77.0428, "America/Lima"),
    _place("quito", "Quito", "Ecuador", -0.1807, -78.4678, "America/Guayaquil"),
    _place("caracas", "Caracas", "Venezuela", 10.4806, -66.9036, "America/Caracas"),
    _place("santiago", "Santiago", "Chile", -33.4489, -70.6693, "America/Santiago"),
    _place("buenos-aires", "Buenos Aires", "Argentina", -34.6037, -58.3816, "America/Argentina/Buenos_Aires"),
    _place("sao-paulo", "Sao Paulo", "Brazil", -23.5558, -46.6396, "America/Sao_Paulo"),
    _place("rio", "Rio de Janeiro", "Brazil", -22.9068, -43.1729, "America/Sao_Paulo"),
    _place("london", "London", "United Kingdom", 51.5074, -0.1278, "Europe/London"),
    _place("dublin", "Dublin", "Ireland", 53.3498, -6.2603, "Europe/Dublin"),
    _place("lisbon", "Lisbon", "Portugal", 38.7223, -9.1393, "Europe/Lisbon"),
    _place("madrid", "Madrid", "Spain", 40.4168, -3.7038, "Europe/Madrid"),
    _place("paris", "Paris", "France", 48.8566, 2.3522, "Europe/Paris"),
    _place("amsterdam", "Amsterdam", "Netherlands", 52.3676, 4.9041, "Europe/Amsterdam"),
    _place("brussels", "Brussels", "Belgium", 50.8503, 4.3517, "Europe/Brussels"),
    _place("berlin", "Berlin", "Germany", 52.5200, 13.4050, "Europe/Berlin"),
    _place("vienna", "Vienna", "Austria", 48.2082, 16.3738, "Europe/Vienna"),
    _place("rome", "Rome", "Italy", 41.9028, 12.4964, "Europe/Rome"),
    _place("athens", "Athens", "Greece", 37.9838, 23.7275, "Europe/Athens"),
    _place("stockholm", "Stockholm", "Sweden", 59.3293, 18.0686, "Europe/Stockholm"),
    _place("oslo", "Oslo", "Norway", 59.9139, 10.7522, "Europe/Oslo"),
    _place("copenhagen", "Copenhagen", "Denmark", 55.6761, 12.5683, "Europe/Copenhagen"),
    _place("helsinki", "Helsinki", "Finland", 60.1699, 24.9384, "Europe/Helsinki"),
    _place("reykjavik", "Reykjavik", "Iceland", 64.1466, -21.9426, "Atlantic/Reykjavik"),
    _place("moscow", "Moscow", "Russia", 55.7558, 37.6173, "Europe/Moscow"),
    _place("istanbul", "Istanbul", "Turkey", 41.0082, 28.9784, "Europe/Istanbul"),
    _place("cairo", "Cairo", "Egypt", 30.0444, 31.2357, "Africa/Cairo"),
    _place("casablanca", "Casablanca", "Morocco", 33.5731, -7.5898, "Africa/Casablanca"),
    _place("lagos", "Lagos", "Nigeria", 6.5244, 3.3792, "Africa/Lagos"),
    _place("nairobi", "Nairobi", "Kenya", -1.2921, 36.8219, "Africa/Nairobi"),
    _place("addis-ababa", "Addis Ababa", "Ethiopia", 9.0320, 38.7469, "Africa/Addis_Ababa"),
    _place("johannesburg", "Johannesburg", "South Africa", -26.2041, 28.0473, "Africa/Johannesburg"),
    _place("cape-town", "Cape Town", "South Africa", -33.9249, 18.4241, "Africa/Johannesburg"),
    _place("jerusalem", "Jerusalem", "Israel", 31.7683, 35.2137, "Asia/Jerusalem"),
    _place("dubai", "Dubai", "UAE", 25.2048, 55.2708, "Asia/Dubai"),
    _place("doha", "Doha", "Qatar", 25.2854, 51.5310, "Asia/Qatar"),
    _place("riyadh", "Riyadh", "Saudi Arabia", 24.7136, 46.6753, "Asia/Riyadh"),
    _place("tehran", "Tehran", "Iran", 35.6892, 51.3890, "Asia/Tehran"),
    _place("karachi", "Karachi", "Pakistan", 24.8607, 67.0011, "Asia/Karachi"),
    _place("delhi", "Delhi", "India", 28.6139, 77.2090, "Asia/Kolkata"),
    _place("mumbai", "Mumbai", "India", 19.0760, 72.8777, "Asia/Kolkata"),
    _place("kolkata", "Kolkata", "India", 22.5726, 88.3639, "Asia/Kolkata"),
    _place("bangalore", "Bengaluru", "India", 12.9716, 77.5946, "Asia/Kolkata"),
    _place("chennai", "Chennai", "India", 13.0827, 80.2707, "Asia/Kolkata"),
    _place("dhaka", "Dhaka", "Bangladesh", 23.8103, 90.4125, "Asia/Dhaka"),
    _place("bangkok", "Bangkok", "Thailand", 13.7563, 100.5018, "Asia/Bangkok"),
    _place("hanoi", "Hanoi", "Vietnam", 21.0278, 105.8342, "Asia/Bangkok"),
    _place("ho-chi-minh", "Ho Chi Minh City", "Vietnam", 10.8231, 106.6297, "Asia/Ho_Chi_Minh"),
    _place("singapore", "Singapore", "Singapore", 1.3521, 103.8198, "Asia/Singapore"),
    _place("jakarta", "Jakarta", "Indonesia", -6.2088, 106.8456, "Asia/Jakarta"),
    _place("manila", "Manila", "Philippines", 14.5995, 120.9842, "Asia/Manila"),
    _place("hong-kong", "Hong Kong", "China", 22.3193, 114.1694, "Asia/Hong_Kong"),
    _place("taipei", "Taipei", "Taiwan", 25.0330, 121.5654, "Asia/Taipei"),
    _place("shanghai", "Shanghai", "China", 31.2304, 121.4737, "Asia/Shanghai"),
    _place("beijing", "Beijing", "China", 39.9042, 116.4074, "Asia/Shanghai"),
    _place("seoul", "Seoul", "South Korea", 37.5665, 126.9780, "Asia/Seoul"),
    _place("tokyo", "Tokyo", "Japan", 35.6762, 139.6503, "Asia/Tokyo"),
    _place("osaka", "Osaka", "Japan", 34.6937, 135.5023, "Asia/Tokyo"),
    _place("perth", "Perth", "Australia", -31.9523, 115.8613, "Australia/Perth"),
    _place("sydney", "Sydney", "Australia", -33.8688, 151.2093, "Australia/Sydney"),
    _place("melbourne", "Melbourne", "Australia", -37.8136, 144.9631, "Australia/Melbourne"),
    _place("brisbane", "Brisbane", "Australia", -27.4698, 153.0251, "Australia/Brisbane"),
    _place("auckland", "Auckland", "New Zealand", -36.8509, 174.7645, "Pacific/Auckland"),
)

PLACES: dict[str, Place] = {place.id: place for place in _ROWS}

POPULAR: tuple[str, ...] = (
    "new-york",
    "los-angeles",
    "chicago",
    "austin",
    "miami",
    "london",
    "paris",
    "tokyo",
    "mexico-city",
    "sao-paulo",
    "cairo",
    "mumbai",
    "sydney",
    "lagos",
    "toronto",
    "dubai",
)


def search_places(query: str, *, include: str = "") -> list[Place]:
    text = " ".join(query.split()).casefold()
    if not text:
        found = [PLACES[place_id] for place_id in POPULAR]
    else:
        found = [
            place
            for place in PLACES.values()
            if text in place.city.casefold() or text in place.region.casefold() or text in place.label.casefold()
        ]
        found.sort(key=lambda place: (not place.city.casefold().startswith(text), place.city))
    if include in PLACES and all(place.id != include for place in found):
        found = [PLACES[include], *found]
    return found[:12]
