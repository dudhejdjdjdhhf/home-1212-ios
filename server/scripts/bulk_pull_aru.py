import os
import sys
import json
import psycopg2
from psycopg2.extras import execute_values

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"

def ensure_conv(cur, conv_id):
    cur.execute("""
        INSERT INTO conversations (id, user_id, title, created_at)
        VALUES (%s, 1, 'Aru导入-你好呀', NOW())
        ON CONFLICT (id) DO NOTHING;
    """, (conv_id,))

def save_batch_to_db(messages, conv_id="EBDBDFBA-810A-485D-8BFD-3873970980F4"):
    if not messages:
        return 0
    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()
    ensure_conv(cur, conv_id)
    
    insert_sql = """
        INSERT INTO messages (id, conversation_id, role, content, created_at)
        VALUES %s
        ON CONFLICT (id) DO UPDATE SET content = EXCLUDED.content;
    """
    records = []
    for m in messages:
        mid = m.get("messageId")
        role = m.get("role", "user")
        content = m.get("content", "")
        created_at = m.get("createdAt")
        records.append((mid, conv_id, role, content, created_at))
        
    execute_values(cur, insert_sql, records)
    conn.commit()
    cur.close()
    conn.close()
    return len(records)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            data = json.load(f)
            msgs = data if isinstance(data, list) else data.get("messages", [])
            conv_id = data.get("conversationId", "EBDBDFBA-810A-485D-8BFD-3873970980F4")
            cnt = save_batch_to_db(msgs, conv_id)
            print(f"Saved {cnt} messages")
