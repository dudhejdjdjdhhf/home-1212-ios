import sys
import json
import psycopg2
from psycopg2.extras import execute_values

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"

def main():
    if len(sys.argv) < 2:
        return
    data = json.loads(sys.argv[1])
    conv_id = data.get("conversationId", "EBDBDFBA-810A-485D-8BFD-3873970980F4")
    msgs = data.get("messages", [])
    if not msgs:
        return
    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO conversations (id, user_id, title, created_at)
        VALUES (%s, 1, '你好呀', NOW())
        ON CONFLICT (id) DO NOTHING;
    """, (conv_id,))
    insert_sql = """
        INSERT INTO messages (id, conversation_id, role, content, created_at)
        VALUES %s
        ON CONFLICT (id) DO UPDATE SET content = EXCLUDED.content;
    """
    records = []
    for m in msgs:
        records.append((m.get("messageId"), conv_id, m.get("role", "user"), m.get("content", ""), m.get("createdAt")))
    execute_values(cur, insert_sql, records)
    conn.commit()
    cur.close()
    conn.close()
    print(f"Batch imported: {len(records)}")

if __name__ == "__main__":
    main()
