import sys
import json
import psycopg2
from psycopg2.extras import execute_values

DB_URI = "postgresql://postgres:postgres1212@127.0.0.1:5432/db1212"

def import_batch(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    conversation_id = data.get("conversationId", "00000000-0000-0000-0000-000000000001")
    msgs = data.get("messages", [])
    if not msgs:
        print("No messages to import")
        return 0

    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()

    # 确保 conversation 存在
    cur.execute("""
        INSERT INTO conversations (id, user_id, title, created_at)
        VALUES (%s, 1, 'Aru历史对话', NOW())
        ON CONFLICT (id) DO NOTHING;
    """, (conversation_id,))

    # 批量插入 messages
    insert_sql = """
        INSERT INTO messages (id, conversation_id, role, content, created_at)
        VALUES %s
        ON CONFLICT (id) DO NOTHING;
    """
    records = []
    for m in msgs:
        # Aru messageId 如果是 UUID 则直接用，否则由数据库或生成
        mid = m.get("messageId")
        role = m.get("role", "user")
        content = m.get("content", "")
        created_at = m.get("createdAt")
        records.append((mid, conversation_id, role, content, created_at))

    execute_values(cur, insert_sql, records)
    conn.commit()
    cur.close()
    conn.close()
    print(f"Successfully imported {len(records)} messages")
    return len(records)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        import_batch(sys.argv[1])
    else:
        print("Usage: python3 import_messages.py <json_path>")
