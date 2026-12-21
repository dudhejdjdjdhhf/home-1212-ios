import os
import sys
import json
import psycopg2
from psycopg2.extras import execute_values

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"

def ensure_conv(cur, conv_id, title="Aru历史导入"):
    cur.execute("""
        INSERT INTO conversations (id, user_id, title, created_at)
        VALUES (%s, 1, %s, NOW())
        ON CONFLICT (id) DO NOTHING;
    """, (conv_id, title))

def insert_messages_batch(msgs_json_str):
    try:
        data = json.loads(msgs_json_str)
    except Exception as e:
        print("JSON parse error:", e)
        return 0

    conv_id = data.get("conversationId", "EBDBDFBA-810A-485D-8BFD-3873970980F4")
    msgs = data.get("messages", [])
    if not msgs:
        return 0

    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()
    ensure_conv(cur, conv_id, "Aru历史导入")

    insert_sql = """
        INSERT INTO messages (id, conversation_id, role, content, created_at)
        VALUES %s
        ON CONFLICT (id) DO UPDATE SET content = EXCLUDED.content;
    """
    records = []
    for m in msgs:
        mid = m.get("messageId")
        role = m.get("role", "user")
        content = m.get("content", "")
        created_at = m.get("createdAt")
        records.append((mid, conv_id, role, content, created_at))

    execute_values(cur, insert_sql, records)
    conn.commit()
    cur.close()
    conn.close()
    print(f"Successfully inserted {len(records)} messages. Next cursor: {data.get('nextCursor')}")
    return len(records)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            insert_messages_batch(f.read())
