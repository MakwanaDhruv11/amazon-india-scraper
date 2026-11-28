import os
from dotenv import load_dotenv

load_dotenv()

# Database Configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "amazon_category_url")

# Scraper Settings
BASE_URL = "https://www.amazon.in"
DEFAULT_NODE_ID = "976419031"
MAX_PAGES_PER_CATEGORY = 2
MAX_RETRIES = 3

# Supported curl_cffi Browser Profiles
BROWSER_PROFILES = [
    "chrome120",
    "chrome124",
    "safari15_5",
    "edge101",
]

# Optional Proxies (Add in .env as comma-separated URLs if needed)
PROXIES = [p.strip() for p in os.getenv("PROXIES", "").split(",") if p.strip()]

# Request Headers
HEADERS = {
    "Referer": f"{BASE_URL}/b?node={DEFAULT_NODE_ID}",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "device-memory": "8",
    "downlink": "10",
    "dpr": "1.5",
    "ect": "4g",
    "rtt": "50",
    "sec-ch-device-memory": "8",
    "sec-ch-dpr": "1.5",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-ch-viewport-width": "1280",
    "viewport-width": "1280",
}