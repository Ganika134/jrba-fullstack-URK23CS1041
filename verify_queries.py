
# Step 5.7 – Verify all five SQL queries

import sqlite3
import re

connection = sqlite3.connect(":memory:")
connection.row_factory = sqlite3.Row

connection.executescript(open("schema.sql").read())
connection.executescript(open("seed.sql").read())

with open("queries.sql", "r") as file:
    sql_content = file.read()

queries = re.split(r"-- Q[1-5]:.*", sql_content)[1:]

for index, query in enumerate(queries, start=1):
    query = query.strip()

    if not query:
        continue

    print(f"\nQ{index} RESULTS")
    print("-" * 50)

    cursor = connection.execute(query)

    for row in cursor.fetchall():
        print(dict(row))

connection.close()
print("\nAll five queries executed successfully!")
