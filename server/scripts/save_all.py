import json
import psycopg2
from psycopg2.extras import execute_values

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"

def save(data_str):
    data = json.loads(data_str)
    conv_id = data.get("conversationId", "EBDBDFBA-810A-485D-8BFD-3873970980F4")
    msgs = data.get("messages", [])
    if not msgs:
        return 0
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
    return len(records)

if __name__ == "__main__":
    import sys
    print(save(sys.stdin.read()))
