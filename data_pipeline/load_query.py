
import sqlite3, pandas as pd

df = pd.read_csv("books_dataset.csv")
conn = sqlite3.connect("books.db")

# TASK 4: Schema with PK/FK
conn.executescript("""
CREATE TABLE IF NOT EXISTS categories(category_id INTEGER PRIMARY KEY, category_name TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS books(book_id INTEGER PRIMARY KEY, title TEXT, price_gbp REAL, price_inr REAL, rating INT, in_stock INT, category_id INT, FOREIGN KEY(category_id) REFERENCES categories(category_id));
""")

cat_map = {name:i+1 for i,name in enumerate(df.category.unique())}
pd.DataFrame({"category_id":list(cat_map.values()), "category_name":list(cat_map.keys())}).to_sql("categories", conn, if_exists="replace", index=False)
df["category_id"]=df.category.map(cat_map)
df[["title","price_gbp","price_inr","rating","in_stock","category_id"]].astype({"in_stock":int}).to_sql("books", conn, if_exists="replace", index=False)

# TASK 5: 5 Queries
queries = {
"1_SELECT_WHERE": "SELECT title, price_inr FROM books WHERE price_inr > 3000 ORDER BY price_inr DESC LIMIT 3;",
"2_DISTINCT": "SELECT DISTINCT category_name FROM categories;",
"3_BETWEEN": "SELECT title, rating FROM books WHERE rating BETWEEN 4 AND 5;",
"4_IN": "SELECT title FROM books WHERE rating IN (1,2) AND in_stock=1 LIMIT 3;",
"5_JOIN": "SELECT c.category_name, b.title, b.rating FROM books b JOIN categories c ON b.category_id=c.category_id WHERE b.rating=5 LIMIT 5;"
}

with open("query_outputs.txt","w") as f:
    for name,sql in queries.items():
        res = pd.read_sql(sql, conn)
        f.write(f"\n--- {name} ---\n{sql}\n{res}\n")
        print(res)

# TASK 6: Validate JOIN with pd.merge
books = pd.read_sql("SELECT * FROM books", conn)
cats = pd.read_sql("SELECT * FROM categories", conn)
merged = pd.merge(books, cats, on="category_id")
sql_join = pd.read_sql(queries["5_JOIN"], conn)
print("\nPandas merge shape:", merged.shape, " SQL shape:", sql_join.shape)
conn.close()
