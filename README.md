# Amazon India Category & Product Scraper

A modular Python web scraper built to extract category URLs and product listings (ASIN, title, price, product URL) from Amazon India (`amazon.in`) and store them cleanly in MySQL.

## Problem & Solution
Amazon India uses strict TLS fingerprinting, bot challenges, and embedded `<raw-html>` payloads that break standard `requests` + `BeautifulSoup` scrapers. This project solves that by using **`curl_cffi`** with randomized browser impersonation profiles, session warm-ups, automatic challenge detection/rotation, and **`parsel`** XPath selectors.

## Key Features
- **Anti-Bot Handling:** Rotates `curl_cffi` browser fingerprints (`chrome120`, `chrome124`, `safari15_5`, `edge101`) with session warm-ups and cooldown retries.
- **Hidden Payload Decoding:** Extracts products from both standard DOM and HTML-escaped `<raw-html>` blocks.
- **Automated Pagination:** Handles both standard "Next Page" and "See All Results" category transitions.
- **MySQL Integration:** Uses `UNIQUE` constraints and `INSERT IGNORE` to prevent duplicate categories and ASINs.

## Tech Stack
- Python 3.12
- `curl_cffi`
- `parsel` (XPath)
- `pymysql` (MySQL)
- `python-dotenv`

## How to Run

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt