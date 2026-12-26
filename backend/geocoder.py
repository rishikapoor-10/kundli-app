"""
City Geocoding Service
Provides instant latitude, longitude, and timezone lookup using:
1. A curated offline database of major Indian cities, neighborhoods (incl. Mumbai Chowpatty),
   and global cities so lookup works instantaneously even without internet access.
2. Live OpenStreetMap Nominatim fallback when online for any unlisted city.
"""

import json
import urllib.parse
import urllib.request
from typing import Dict, Any, List, Optional

# Curated offline database (lowercase keys -> display name, lat, lon, timezone)
CITY_DB: List[Dict[str, Any]] = [
    {"name": "Mumbai, Chowpatti, Maharashtra, India", "lat": 18.9543, "lon": 72.8128, "tz": "Asia/Kolkata", "aliases": ["chowpatti", "chowpatty", "girgaum chowpatty", "mumbai chowpatti", "mumbai, chowpatti"]},
    {"name": "Mumbai, Maharashtra, India", "lat": 19.0760, "lon": 72.8777, "tz": "Asia/Kolkata", "aliases": ["mumbai", "bombay"]},
    {"name": "New Delhi, Delhi, India", "lat": 28.6139, "lon": 77.2090, "tz": "Asia/Kolkata", "aliases": ["delhi", "new delhi"]},
    {"name": "Bengaluru, Karnataka, India", "lat": 12.9716, "lon": 77.5946, "tz": "Asia/Kolkata", "aliases": ["bangalore", "bengaluru"]},
    {"name": "Pune, Maharashtra, India", "lat": 18.5204, "lon": 73.8567, "tz": "Asia/Kolkata", "aliases": ["pune", "poona"]},
    {"name": "Chennai, Tamil Nadu, India", "lat": 13.0827, "lon": 80.2707, "tz": "Asia/Kolkata", "aliases": ["chennai", "madras"]},
    {"name": "Kolkata, West Bengal, India", "lat": 22.5726, "lon": 88.3639, "tz": "Asia/Kolkata", "aliases": ["kolkata", "calcutta"]},
    {"name": "Hyderabad, Telangana, India", "lat": 17.3850, "lon": 78.4867, "tz": "Asia/Kolkata", "aliases": ["hyderabad"]},
    {"name": "Ahmedabad, Gujarat, India", "lat": 23.0225, "lon": 72.5714, "tz": "Asia/Kolkata", "aliases": ["ahmedabad"]},
    {"name": "Surat, Gujarat, India", "lat": 21.1702, "lon": 72.8311, "tz": "Asia/Kolkata", "aliases": ["surat"]},
    {"name": "Jaipur, Rajasthan, India", "lat": 26.9124, "lon": 75.7873, "tz": "Asia/Kolkata", "aliases": ["jaipur"]},
    {"name": "Lucknow, Uttar Pradesh, India", "lat": 26.8467, "lon": 80.9462, "tz": "Asia/Kolkata", "aliases": ["lucknow"]},
    {"name": "Varanasi, Uttar Pradesh, India", "lat": 25.3176, "lon": 82.9739, "tz": "Asia/Kolkata", "aliases": ["varanasi", "benaras", "kashi"]},
    {"name": "Kanpur, Uttar Pradesh, India", "lat": 26.4499, "lon": 80.3319, "tz": "Asia/Kolkata", "aliases": ["kanpur"]},
    {"name": "Nagpur, Maharashtra, India", "lat": 21.1458, "lon": 79.0882, "tz": "Asia/Kolkata", "aliases": ["nagpur"]},
    {"name": "Indore, Madhya Pradesh, India", "lat": 22.7196, "lon": 75.8577, "tz": "Asia/Kolkata", "aliases": ["indore"]},
    {"name": "Bhopal, Madhya Pradesh, India", "lat": 23.2599, "lon": 77.4126, "tz": "Asia/Kolkata", "aliases": ["bhopal"]},
    {"name": "Chandigarh, India", "lat": 30.7333, "lon": 76.7794, "tz": "Asia/Kolkata", "aliases": ["chandigarh"]},
    {"name": "Amritsar, Punjab, India", "lat": 31.6340, "lon": 74.8723, "tz": "Asia/Kolkata", "aliases": ["amritsar"]},
    {"name": "Ludhiana, Punjab, India", "lat": 30.9010, "lon": 75.8573, "tz": "Asia/Kolkata", "aliases": ["ludhiana"]},
    {"name": "Jodhpur, Rajasthan, India", "lat": 26.2389, "lon": 73.0243, "tz": "Asia/Kolkata", "aliases": ["jodhpur"]},
    {"name": "Udaipur, Rajasthan, India", "lat": 24.5854, "lon": 73.7125, "tz": "Asia/Kolkata", "aliases": ["udaipur"]},
    {"name": "Patna, Bihar, India", "lat": 25.5941, "lon": 85.1376, "tz": "Asia/Kolkata", "aliases": ["patna"]},
    {"name": "Kochi, Kerala, India", "lat": 9.9312, "lon": 76.2673, "tz": "Asia/Kolkata", "aliases": ["kochi", "cochin"]},
    {"name": "Thiruvananthapuram, Kerala, India", "lat": 8.5241, "lon": 76.9366, "tz": "Asia/Kolkata", "aliases": ["trivandrum", "thiruvananthapuram"]},
    {"name": "Coimbatore, Tamil Nadu, India", "lat": 11.0168, "lon": 76.9558, "tz": "Asia/Kolkata", "aliases": ["coimbatore"]},
    {"name": "Madurai, Tamil Nadu, India", "lat": 9.9252, "lon": 78.1198, "tz": "Asia/Kolkata", "aliases": ["madurai"]},
    {"name": "Guwahati, Assam, India", "lat": 26.1445, "lon": 91.7362, "tz": "Asia/Kolkata", "aliases": ["guwahati"]},
    {"name": "Bhubaneswar, Odisha, India", "lat": 20.2961, "lon": 85.8245, "tz": "Asia/Kolkata", "aliases": ["bhubaneswar"]},
    {"name": "Dehradun, Uttarakhand, India", "lat": 30.3165, "lon": 78.0322, "tz": "Asia/Kolkata", "aliases": ["dehradun"]},
    {"name": "Shimla, Himachal Pradesh, India", "lat": 31.1048, "lon": 77.1734, "tz": "Asia/Kolkata", "aliases": ["shimla"]},
    {"name": "Goa (Panaji), India", "lat": 15.4909, "lon": 73.8278, "tz": "Asia/Kolkata", "aliases": ["goa", "panaji"]},
    {"name": "Nashik, Maharashtra, India", "lat": 19.9975, "lon": 73.7898, "tz": "Asia/Kolkata", "aliases": ["nashik"]},
    {"name": "Thane, Maharashtra, India", "lat": 19.2183, "lon": 72.9781, "tz": "Asia/Kolkata", "aliases": ["thane"]},
    {"name": "Navi Mumbai, Maharashtra, India", "lat": 19.0330, "lon": 73.0297, "tz": "Asia/Kolkata", "aliases": ["navi mumbai"]},
    {"name": "Noida, Uttar Pradesh, India", "lat": 28.5355, "lon": 77.3910, "tz": "Asia/Kolkata", "aliases": ["noida"]},
    {"name": "Gurugram, Haryana, India", "lat": 28.4595, "lon": 77.0266, "tz": "Asia/Kolkata", "aliases": ["gurgaon", "gurugram"]},
    {"name": "Vadodara, Gujarat, India", "lat": 22.3072, "lon": 73.1812, "tz": "Asia/Kolkata", "aliases": ["vadodara", "baroda"]},
    {"name": "Rajkot, Gujarat, India", "lat": 22.3039, "lon": 70.8022, "tz": "Asia/Kolkata", "aliases": ["rajkot"]},
    {"name": "Agra, Uttar Pradesh, India", "lat": 27.1767, "lon": 78.0081, "tz": "Asia/Kolkata", "aliases": ["agra"]},
    {"name": "London, United Kingdom", "lat": 51.5074, "lon": -0.1278, "tz": "Europe/London", "aliases": ["london"]},
    {"name": "New York, USA", "lat": 40.7128, "lon": -74.0060, "tz": "America/New_York", "aliases": ["new york", "nyc"]},
    {"name": "Los Angeles, USA", "lat": 34.0522, "lon": -118.2437, "tz": "America/Los_Angeles", "aliases": ["los angeles", "la"]},
    {"name": "San Francisco, USA", "lat": 37.7749, "lon": -122.4194, "tz": "America/Los_Angeles", "aliases": ["san francisco"]},
    {"name": "Dubai, UAE", "lat": 25.2048, "lon": 55.2708, "tz": "Asia/Dubai", "aliases": ["dubai"]},
    {"name": "Singapore", "lat": 1.3521, "lon": 103.8198, "tz": "Asia/Singapore", "aliases": ["singapore"]},
    {"name": "Sydney, Australia", "lat": -33.8688, "lon": 151.2093, "tz": "Australia/Sydney", "aliases": ["sydney"]},
    {"name": "Toronto, Canada", "lat": 43.6532, "lon": -79.3832, "tz": "America/Toronto", "aliases": ["toronto"]},
]


def lookup_city(query: str) -> Optional[Dict[str, Any]]:
    """
    Search offline city database first; if no match, attempt OpenStreetMap Nominatim lookup.
    """
    q = (query or "").strip().lower()
    if not q:
        return None

    # 1. Exact alias or full-name match
    for entry in CITY_DB:
        if q == entry["name"].lower() or q in entry["aliases"]:
            return {"name": entry["name"], "latitude": entry["lat"], "longitude": entry["lon"], "timezone": entry["tz"], "source": "built-in"}

    # 2. Substring match (prefer Chowpatty when both mumbai & chowpatty are present)
    matches = []
    for entry in CITY_DB:
        if q in entry["name"].lower() or any(q in a for a in entry["aliases"]):
            matches.append(entry)
    if matches:
        best = matches[0]
        return {"name": best["name"], "latitude": best["lat"], "longitude": best["lon"], "timezone": best["tz"], "source": "built-in"}

    # 3. Live OpenStreetMap Nominatim fallback
    try:
        url = f"https://nominatim.openstreetmap.org/search?format=json&limit=1&q={urllib.parse.quote(query)}"
        req = urllib.request.Request(url, headers={"User-Agent": "NirayanaKundliApp/1.0"})
        with urllib.request.urlopen(req, timeout=4) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data:
                item = data[0]
                return {
                    "name": item.get("display_name", query),
                    "latitude": round(float(item["lat"]), 4),
                    "longitude": round(float(item["lon"]), 4),
                    "timezone": "Asia/Kolkata" if "india" in item.get("display_name", "").lower() else "UTC",
                    "source": "nominatim",
                }
    except Exception:
        pass

    return None
