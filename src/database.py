import pymysql
from src.config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME


def get_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
    )


def init_tables(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INT AUTO_INCREMENT PRIMARY KEY,
            url VARCHAR(700) UNIQUE NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INT AUTO_INCREMENT PRIMARY KEY,
            category_url VARCHAR(700),
            asin VARCHAR(50) UNIQUE,
            title TEXT,
            price VARCHAR(50),
            product_url VARCHAR(700)
        )
    """)


def insert_category(cursor, url):
    cursor.execute("INSERT IGNORE INTO categories (url) VALUES (%s)", (url,))
    return cursor.rowcount == 1


def fetch_all_categories(cursor):
    cursor.execute("SELECT url FROM categories")
    return [row[0] for row in cursor.fetchall()]


def insert_product(cursor, category_url, product):
    cursor.execute(
        """
        INSERT IGNORE INTO products
        (category_url, asin, title, price, product_url)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (
            category_url,
            product["asin"],
            product["title"],
            product["price"],
            product["product_url"],
        ),
    )
    return cursor.rowcount == 1