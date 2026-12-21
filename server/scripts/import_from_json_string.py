import sys
import json
import psycopg2
from psycopg2.extras import execute_values

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"

def main():
    if len(sys.argv) < 2:
        print("0")
        sys.exit(0)

    raw_data = sys.argv[1]
    data = json.loads(raw_data)
    
    msgs = data if isinstance(data, list) else data.get("messages", [])
    conversation_id = "00000000-0000-0000-0000-000000000001" if isinstance(data, list) else data.get("conversationId", "00000000-0000-0000-0000-000000000001")

    if not msgs:
        print("0")
        sys.exit(0)

    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO conversations (id, user_id, title, created_at)
        VALUES (%s, 1, 'Aru历史对话', NOW())
        ON CONFLICT (id) DO NOTHING;
    """, (conversation_id,))

    insert_sql = """
        INSERT INTO messages (id, conversation_id, role, content, created_at)
        VALUES %s
        ON CONFLICT (id) DO NOTHING;
    """
    records = []
    for m in msgs:
        mid = m.get("messageId")
        role = m.get("role", "user")
        content = m.get("content", "")
        created_at = m.get("createdAt")
        records.append((mid, conversation_id, role, content, created_at))

    execute_values(cur, insert_sql, records)
    conn.commit()
    cur.close()
    conn.close()
    print(len(records))

if __name__ == "__main__":
    main()
