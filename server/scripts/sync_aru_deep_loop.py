import json
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
import uuid

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"

def main():
    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()
    cur.execute("SELECT count(*) FROM messages;")
    print(f"Current total messages in DB: {cur.fetchone()[0]}")
    conn.close()

if __name__ == '__main__':
    main()
