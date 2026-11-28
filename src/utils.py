import html
import os
import random
import re
import time
from curl_cffi import requests
from parsel import Selector
from src.config import BASE_URL, BROWSER_PROFILES, HEADERS, MAX_RETRIES, PROXIES


def create_session():
    browser = random.choice(BROWSER_PROFILES)
    session = requests.Session(impersonate=browser)
    session.headers.update(HEADERS.copy())

    if PROXIES:
        proxy = random.choice(PROXIES)
        session.proxies = {"http": proxy, "https": proxy}

    print(f"New Session Created | Browser: {browser}")
    return session


def warm_up_session(session):
    """Visits homepage to initialize genuine session cookies."""
    try:
        session.get(BASE_URL, timeout=15)
        time.sleep(random.uniform(2.0, 4.0))
    except Exception as e:
        print(f"Warm-up Warning: {e}")


def get_asin_from_link(url):
    if not url:
        return None
    match = re.search(r"/(?:dp|gp/product)/([A-Z0-9]{10})", url)
    return match.group(1) if match else None


def is_amazon_challenge(response_text):
    text = response_text.lower()
    challenge_markers = [
        "bm-verify",
        "/_sec/verify?provider=interstitial",
        "triggerinterstitialchallenge",
        "errors/validatecaptcha",
        "enter the characters you see below",
    ]
    return any(marker in text for marker in challenge_markers)


def get_page_selectors(response_text):
    """Parses both standard HTML and embedded raw-html payloads."""
    sel = Selector(text=response_text)
    page_selectors = [sel]

    raw_payloads = sel.xpath("//raw-html[@data-payload]/@data-payload").getall()
    for payload in raw_payloads:
        decoded_html = html.unescape(payload)
        page_selectors.append(Selector(text=decoded_html))

    return sel, page_selectors, len(raw_payloads)


def save_debug_html(response_text, filename):
    os.makedirs("debug_html", exist_ok=True)
    filepath = os.path.join("debug_html", filename)
    with open(filepath, "w", encoding="utf-8") as file:
        file.write(response_text)
    print(f"Debug HTML Saved: {filepath}")


def fetch_page(session, url, category_index, page_num):
    """Fetches a page with automatic retry and browser profile rotation on blocks."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = session.get(url, timeout=20)
            print(
                f"Attempt {attempt} | Status: {response.status_code} | Length: {len(response.text)}"
            )

            if response.status_code == 200 and not is_amazon_challenge(response.text):
                session.headers["Referer"] = url
                return response, session

            print("Blocked / Bot Challenge detected. Rotating browser session...")
            if attempt == MAX_RETRIES:
                save_debug_html(
                    response.text, f"blocked_cat_{category_index}_page_{page_num}.html"
                )

        except Exception as e:
            print(f"Attempt {attempt} Request Error: {e}")

        session.close()
        sleep_time = random.uniform(8.0, 15.0)
        print(f"Sleeping {sleep_time:.1f}s before retry...")
        time.sleep(sleep_time)

        session = create_session()
        warm_up_session(session)

    return None, session