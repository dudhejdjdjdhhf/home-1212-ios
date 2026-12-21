import json
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
import uuid

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"

def sync():
    with open('/var/lib/aru-selfhost/data/state.json', 'r', encoding='utf-8') as f:
        state = json.load(f)

    turns = state.get('conversationTurns', [])
    print(f"Total turns in state.json: {len(turns)}")

    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()

    # 获取现有 conversations
    cur.execute("SELECT id FROM conversations;")
    existing_convs = set(str(row[0]) for row in cur.fetchall())

    # 找出所有涉及的 conversationId 并补充进 conversations 表
    conv_ids = set()
    for t in turns:
        cid = t.get('conversationId')
        if cid:
            try:
                # 校验是否合法 uuid
                valid_cid = str(uuid.UUID(cid))
                conv_ids.add(valid_cid)
            except:
                pass

    for cid in conv_ids:
        if cid not in existing_convs:
            cur.execute("""
                INSERT INTO conversations (id, user_id, title, created_at)
                VALUES (%s, 1, '历史同步对话', NOW())
                ON CONFLICT (id) DO NOTHING;
            """, (cid,))
            existing_convs.add(cid)

    imported = 0
    records = []
    for t in turns:
        cid = t.get('conversationId')
        preview = t.get('notificationPreview')
        if not preview or not cid:
            continue
        
        try:
            valid_cid = str(uuid.UUID(cid))
        except:
            continue

        raw_id = t.get('clientTurnId') or t.get('turnId')
        try:
            msg_uuid = str(uuid.UUID(raw_id))
        except:
            msg_uuid = str(uuid.uuid4())

        # 时间戳处理 (可能是毫秒/秒/���符串)
        ts = t.get('createdAt') or t.get('startedAt')
        dt = datetime.now()
        if ts:
            if isinstance(ts, (int, float)):
                if ts > 100000000000: # 毫秒
                    dt = datetime.fromtimestamp(ts / 1000.0)
                else:
                    dt = datetime.fromtimestamp(ts)
            elif isinstance(ts, str):
                try:
                    dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
                except:
                    dt = datetime.now()

        records.append((msg_uuid, valid_cid, 'assistant', preview, dt))

    print(f"Valid records with preview: {len(records)}")
    if records:
        execute_values(cur, """
            INSERT INTO messages (id, conversation_id, role, content, created_at)
            VALUES %s
            ON CONFLICT (id) DO NOTHING;
        """, records)
        imported = len(records)

    conn.commit()
    cur.close()
    conn.close()
    print(f"Sync complete. Inserted {imported} records.")

if __name__ == '__main__':
    sync()
