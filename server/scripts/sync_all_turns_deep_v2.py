import json
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
import uuid

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"

def main():
    with open('/var/lib/aru-selfhost/data/state.json', 'r', encoding='utf-8') as f:
        state = json.load(f)

    turns = state.get('conversationTurns', [])
    print(f"Total turns in state.json: {len(turns)}")

    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()

    cur.execute("SELECT id FROM conversations;")
    existing_convs = set(str(row[0]) for row in cur.fetchall())

    records = []
    target_cid = "ebdbdfba-810a-485d-8bfd-3873970980f4"

    for t in turns:
        cid = t.get('conversationId')
        if not cid:
            continue
        try:
            valid_cid = str(uuid.UUID(cid))
        except:
            continue

        if valid_cid not in existing_convs:
            cur.execute("""
                INSERT INTO conversations (id, user_id, title, created_at)
                VALUES (%s, 1, '历史同步对话', NOW())
                ON CONFLICT (id) DO NOTHING;
            """, (valid_cid,))
            existing_convs.add(valid_cid)

        # 尝试提取各种可能的文本字段
        preview = t.get('notificationPreview') or ""
        title = t.get('notificationTitle') or ""
        failure = t.get('failureMessage') or ""
        summary = t.get('summary') or ""
        
        # 看看有没有其他字段
        content = preview or summary or failure or (f"[{title}]" if title else "")
        if not content:
            continue

        raw_id = t.get('clientTurnId') or t.get('turnId')
        try:
            msg_uuid = str(uuid.UUID(raw_id))
        except:
            msg_uuid = str(uuid.uuid4())

        ts = t.get('createdAt') or t.get('startedAt') or t.get('completedAt')
        dt = datetime.now()
        if ts:
            if isinstance(ts, (int, float)):
                if ts > 100000000000:
                    dt = datetime.fromtimestamp(ts / 1000.0)
                else:
                    dt = datetime.fromtimestamp(ts)
            elif isinstance(ts, str):
                try:
                    dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
                except:
                    dt = datetime.now()

        role = 'assistant'
        records.append((msg_uuid, valid_cid, role, content, dt))

    if records:
        execute_values(cur, """
            INSERT INTO messages (id, conversation_id, role, content, created_at)
            VALUES %s
            ON CONFLICT (id) DO UPDATE SET content = EXCLUDED.content;
        """, records)

    conn.commit()
    
    cur.execute("SELECT count(*) FROM messages;")
    total = cur.fetchone()[0]
    
    cur.execute("SELECT c.title, count(m.id) FROM conversations c LEFT JOIN messages m ON m.conversation_id = c.id GROUP BY c.title;")
    rows = cur.fetchall()
    
    cur.close()
    conn.close()
    print(f"Total messages in DB now: {total}")
    for r in rows:
        print(f"  {r[0]}: {r[1]}")

if __name__ == '__main__':
    main()
