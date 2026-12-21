import sys
import json
import psycopg2
from psycopg2.extras import execute_values

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"

def import_data(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()

    # 1. 导入记忆
    memories_list = data.get("memories", [])
    if memories_list:
        cur.execute("SELECT key FROM memories;")
        existing_keys = set(row[0] for row in cur.fetchall())
        mem_records = []
        for mem in memories_list:
            key = mem.get("key", "")
            content = mem.get("content", "")
            cat = mem.get("category", "fact")
            if key and key not in existing_keys:
                mem_records.append((1, key, content, cat, 1))
        if mem_records:
            execute_values(cur, """
                INSERT INTO memories (user_id, key, content, category, importance)
                VALUES %s;
            """, mem_records)
            print(f"Imported {len(mem_records)} new memories.")

    # 2. 导入日总结 / 历史事件
    summaries = data.get("summaries", [])
    if summaries:
        for s in summaries:
            cur.execute("""
                INSERT INTO daily_summaries (user_id, date, title, content)
                VALUES (%s, %s, %s, %s);
            """, (1, s.get("date", "2026-12-20"), s.get("title", "日记"), s.get("content", "")))
        print(f"Imported {len(summaries)} daily summaries.")

    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        import_data(sys.argv[1])
