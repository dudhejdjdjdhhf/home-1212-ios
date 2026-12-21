import sys
import json
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
import uuid

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"

def main():
    if len(sys.argv) < 2:
        print("Usage: pull_aru_sync.py <json_file>")
        return

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        data = json.load(f)

    conv_id = data.get("conversationId", "EBDBDFBA-810A-485D-8BFD-3873970980F4")
    msgs = data.get("messages", [])
    if not msgs:
        print("No messages in batch")
        return

    try:
        valid_cid = str(uuid.UUID(conv_id))
    except:
        valid_cid = "ec7311bd-c47a-4a89-a45c-54cadc160cad"

    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO conversations (id, user_id, title, created_at)
        VALUES (%s, 1, '你好呀 (Aru导入)', NOW())
        ON CONFLICT (id) DO NOTHING;
    """, (valid_cid,))

    records = []
    for m in msgs:
        raw_mid = m.get("messageId")
        try:
            mid = str(uuid.UUID(raw_mid))
        except:
            mid = str(uuid.uuid4())

        role = m.get("role", "user")
        content = m.get("content", "")
        created_at_raw = m.get("createdAt")
        
        dt = datetime.now()
        if created_at_raw:
            try:
                dt = datetime.fromisoformat(created_at_raw.replace('Z', '+00:00'))
            except:
                pass

        records.append((mid, valid_cid, role, content, dt))

    execute_values(cur, """
        INSERT INTO messages (id, conversation_id, role, content, created_at)
        VALUES %s
        ON CONFLICT (id) DO UPDATE SET content = EXCLUDED.content;
    """, records)

    conn.commit()
    cur.close()
    conn.close()
    print(f"Imported {len(records)} messages. Next cursor: {data.get('nextCursor')}")

if __name__ == "__main__":
    main()
