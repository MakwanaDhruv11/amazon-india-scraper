import random
import re
import time
from urllib.parse import urljoin
from src.config import BASE_URL, MAX_PAGES_PER_CATEGORY
from src.database import (
    fetch_all_categories,
    get_connection,
    init_tables,
    insert_product,
)
from src.utils import (
    create_session,
    fetch_page,
    get_asin_from_link,
    get_page_selectors,
    save_debug_html,
    warm_up_session,
)


def extract_products(page_selectors):
    unique_products = []
    seen_asins = set()

    for page_sel in page_selectors:
        product_cards = page_sel.xpath(
            '//div[@data-component-type="s-search-result" and @data-asin!=""]'
        )
        if not product_cards:
            product_cards = page_sel.xpath(
                '//div[contains(@class,"a-spacing-base desktop")]'
            )

        for prod in product_cards:
            asin = prod.xpath("./@data-asin").get()
            relative_url = prod.xpath(
                './/a[contains(@href, "/dp/") or contains(@href, "/gp/product/")]/@href'
            ).get()

            full_product_url = (
                urljoin(BASE_URL, relative_url) if relative_url else None
            )

            if not asin:
                asin = get_asin_from_link(full_product_url)
            if not asin or asin in seen_asins:
                continue

            if not full_product_url or full_product_url.rstrip("/") == BASE_URL:
                full_product_url = f"{BASE_URL}/dp/{asin}"

            seen_asins.add(asin)

            title_parts = prod.xpath(
                './/h2//span/text() | .//div[@data-cy="title-recipe"]//span//text()'
            ).getall()
            title = " ".join(t.strip() for t in title_parts if t.strip()) or "No Title"

            price = prod.xpath('.//span[@class="a-price-whole"]//text()').get()
            price = price.replace(",", "").strip() if price else "N/A"

            unique_products.append(
                {
                    "asin": asin,
                    "title": title,
                    "price": price,
                    "product_url": full_product_url,
                }
            )

    return unique_products


def find_next_page(page_selectors):
    next_xpaths = [
        '//a[contains(@class,"s-pagination-next")]/@href',
        '//a[@aria-label="Go to next page"]/@href',
        '//li[contains(@class,"a-last")]/a/@href',
        '//a[contains(@class,"pagnNext")]/@href',
    ]
    for page_sel in page_selectors:
        for xpath in next_xpaths:
            next_link = page_sel.xpath(xpath).get()
            if next_link:
                return next_link
    return None


def find_see_all_link(page_selectors):
    for page_sel in page_selectors:
        see_all = page_sel.xpath(
            '//*[@id="apb-desktop-browse-search-see-all"]/@href'
        ).get()
        if see_all:
            return see_all

        see_all = page_sel.xpath('//div[@class="a-cardui-body"]/a/@href').get()
        if see_all and re.search(r"/s(?:\?|/)", see_all):
            return see_all
    return None


def main():
    print("\nConnecting to MySQL database...")
    db = get_connection()
    cursor = db.cursor()
    session = create_session()
    warm_up_session(session)

    try:
        init_tables(cursor)
        db.commit()

        categories = fetch_all_categories(cursor)
        if not categories:
            print("No categories found! Run category_scraper.py first.")
            return

        print(f"Total Categories: {len(categories)}")
        grand_total_found = 0
        grand_total_saved = 0

        for category_index, cat_url in enumerate(categories, start=1):
            current_page_url = cat_url
            page_num = 1
            visited_pages = set()
            category_found = 0
            category_saved = 0

            print("\n" + "=" * 40)
            print(f"CATEGORY {category_index}/{len(categories)}")
            print(f"URL: {cat_url}")
            print("=" * 40)

            session.close()
            session = create_session()
            warm_up_session(session)

            while current_page_url:
                if page_num > MAX_PAGES_PER_CATEGORY:
                    print("Maximum page limit reached.")
                    break
                if current_page_url in visited_pages:
                    print("Already visited page.")
                    break

                visited_pages.add(current_page_url)
                print(f"\nScraping Page: {page_num}")

                response, session = fetch_page(
                    session, current_page_url, category_index, page_num
                )
                if not response:
                    print("Max retries failed. Moving to next category.")
                    break

                sel, page_selectors, raw_count = get_page_selectors(response.text)
                print(f"Raw HTML Blocks: {raw_count}")

                products = extract_products(page_selectors)
                print(f"Unique Products Found: {len(products)}")

                if not products:
                    print("No products found. Title:", sel.xpath("//title/text()").get())
                    save_debug_html(
                        response.text, f"debug_cat_{category_index}_page_{page_num}.html"
                    )

                inserted_count = 0
                for product in products:
                    try:
                        if insert_product(cursor, cat_url, product):
                            inserted_count += 1
                    except Exception as e:
                        print(f"Database Error: {e}")

                db.commit()

                category_found += len(products)
                category_saved += inserted_count
                grand_total_found += len(products)
                grand_total_saved += inserted_count

                print(
                    f"PAGE SUMMARY | Found: {len(products)} | New Saved: {inserted_count}"
                )

                next_page_partial = find_next_page(page_selectors) or find_see_all_link(
                    page_selectors
                )
                if next_page_partial:
                    next_url = urljoin(BASE_URL, next_page_partial)
                    if next_url in visited_pages:
                        break
                    current_page_url = next_url
                    page_num += 1
                    time.sleep(
                        random.uniform(12.0, 20.0)
                        if page_num % 10 == 0
                        else random.uniform(3.5, 6.5)
                    )
                else:
                    print("No more page links found.")
                    current_page_url = None

            print(
                f"\nCATEGORY SUMMARY | Cat: {category_index} | Found: {category_found} | Saved: {category_saved}"
            )
            time.sleep(random.uniform(5.0, 9.0))

        cursor.execute("SELECT COUNT(*) FROM products")
        total_db_products = cursor.fetchone()[0]
        print("\n" + "=" * 40)
        print(f"SCRAPING COMPLETE | Total in DB: {total_db_products}")
        print("=" * 40)

    finally:
        session.close()
        cursor.close()
        db.close()
        print("Session & Database Connection Closed.")


if __name__ == "__main__":
    main()