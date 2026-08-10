import requests, pandas as pd, re, time
from bs4 import BeautifulSoup
import sqlite3

BASE = "https://books.toscrape.com/"
RATE = 105.50
RATING = {"One":1,"Two":2,"Three":3,"Four":4,"Five":5}

def get_books_from_cat(url, cat_name, limit=20):
    data=[]; page=1
    while len(data)<limit:
        u = url if page==1 else url.replace("index.html", f"page-{page}.html")
        soup = BeautifulSoup(requests.get(u, headers={"User-Agent":"Mozilla/5.0"}).content, "html.parser")
        for b in soup.select("article.product_pod"):
            price = float(re.sub(r'[^\d.]','', b.select_one(".price_color").text))
            rating_txt = b.select_one("p.star-rating")["class"][1]
            stock = "In stock" in b.select_one(".availability").text
            data.append({
                "title": b.h3.a["title"],
                "price_gbp": price,
                "rating": RATING.get(rating_txt),
                "in_stock": stock,
                "category": cat_name
            })
            if len(data)>=limit: break
        if not soup.select_one(".next"): break
        page+=1; time.sleep(0.3)
    return data

soup = BeautifulSoup(requests.get(BASE).content, "html.parser")
cats = soup.select(".side_categories a")[2:5] # 3 categories

all_books=[]
for c in cats:
    all_books += get_books_from_cat(BASE + c["href"], c.text.strip())

df = pd.DataFrame(all_books)

# TASK 2: Clean
df["rating"] = df["rating"].fillna(df["rating"].median())
df["price_gbp"] = df["price_gbp"].fillna(df["price_gbp"].median())
df["in_stock"] = df["in_stock"].astype(bool)

# TASK 3: Convert
df["price_inr"] = (df["price_gbp"] * RATE).round(2)

df.to_csv("books_dataset.csv", index=False)
print(f"Scraped {len(df)} books. Saved to CSV")
# DB ki save cheyadam
conn = sqlite3.connect("books.db")
df.to_sql("books", conn, if_exists="replace", index=False)
conn.close()
print("Saved to DB: books.db")