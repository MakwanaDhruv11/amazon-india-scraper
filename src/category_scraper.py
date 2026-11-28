from urllib.parse import urljoin
from curl_cffi import requests
from parsel import Selector
from src.config import BASE_URL, DEFAULT_NODE_ID, HEADERS
from src.database import get_connection, init_tables, insert_category


def main():
    print("Connecting to MySQL database...")
    db = get_connection()
    cursor = db.cursor()
    init_tables(cursor)

    print(f"Fetching categories from Amazon (node={DEFAULT_NODE_ID})...")
    response = requests.get(
        f"{BASE_URL}/b",
        params={"node": DEFAULT_NODE_ID},
        headers=HEADERS,
        impersonate="chrome120",
        timeout=15,
    )

    if response.status_code == 200:
        sel = Selector(text=response.text)
        xpath_links = sel.xpath(
            '//div[@class="a-section a-spacing-none"]//li[contains(@class,"apb-browse")]//a/@href'
        ).getall()

        if xpath_links:
            print(f"Found {len(xpath_links)} category links. Saving to database...\n")
            inserted_count = 0

            for link in xpath_links:
                clean_link = link.replace("&amp;", "&").replace("\\", "")
                fixed_path = clean_link.replace("Cn%3A", "%2Cn%3A").replace(
                    "%2%2Cn", "%2Cn"
                )
                full_url = urljoin(BASE_URL, fixed_path)

                try:
                    if insert_category(cursor, full_url):
                        print(f"[NEW] Saved: {full_url}")
                        inserted_count += 1
                    else:
                        print(f"[SKIP] Already exists: {full_url}")
                except Exception as e:
                    print(f"DB Error: {e}")

            db.commit()
            print(f"\nDone! {inserted_count} new categories saved to MySQL.")
        else:
            print("No category links found in HTML.")
    else:
        print(f"Request failed with status code: {response.status_code}")

    cursor.close()
    db.close()


if __name__ == "__main__":
    main()