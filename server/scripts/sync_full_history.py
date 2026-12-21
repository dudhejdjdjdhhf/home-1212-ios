import urllib.request
import json
import psycopg2
import time

def sync():
    conn = psycopg2.connect('postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212')
    cur = conn.cursor()
    cur.execute("SELECT id FROM messages WHERE conversation_id = 'EBDBDFBA-810A-485D-8BFD-3873970980F4';")
    existing_ids = set(r[0] for r in cur.fetchall())
    print(f"Current existing in DB: {len(existing_ids)}")
    
    # We will let Aru tool pull the rest or script do it
    conn.close()

if __name__ == '__main__':
    sync()
