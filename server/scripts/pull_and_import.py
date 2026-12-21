import json
import psycopg2
from psycopg2.extras import execute_values

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"

def import_batch(batch_data):
    if not batch_data:
        return 0
    msgs = batch_data if isinstance(batch_data, list) else batch_data.get("messages", [])
    conv_id = "00000000-0000-0000-0000-000000000001"
    
    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO conversations (id, user_id, title, created_at)
        VALUES (%s, 1, 'Aru历史对话', NOW())
        ON CONFLICT (id) DO NOTHING;
    """, (conv_id,))
    
    insert_sql = """
        INSERT INTO messages (id, conversation_id, role, content, created_at)
        VALUES %s
        ON CONFLICT (id) DO NOTHING;
    """
    records = []
    for m in msgs:
        records.append((m.get("messageId"), conv_id, m.get("role", "user"), m.get("content", ""), m.get("createdAt")))
        
    execute_values(cur, insert_sql, records)
    conn.commit()
    cur.close()
    conn.close()
    return len(records)

print("Pull & import module ready")
