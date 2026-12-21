#!/usr/bin/env python3
"""
后台自动化脚本：通过 Aru 的 readConversationHistory 接口逐页读取完整聊天记录，写入 1212 数据库。
运行方式：nohup python3 /root/1212/server/scripts/aru_auto_sync.py > /root/1212/server/scripts/sync.log 2>&1 &

原理：模拟 Aru App 调用 readConversationHistory，通过服务器本地的 Aru Self-Hosted API 转发。
但 Aru Self-Hosted 没有直接读聊天历史的 API，所以我们用另一个方法：
直接读 Aru 的备份文件（如果有的话）。
"""
import json
import os
import sys
import time
import glob
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
import uuid
import tarfile
import io

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"
BACKUP_DIR = "/var/lib/aru-selfhost/data/backup-snapshots"
DATA_DIR = "/var/lib/aru-selfhost/data"
LOG_FILE = "/root/1212/server/scripts/sync.log"

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)

def scan_for_conversation_data():
    """扫描 Aru 数据目录，找到所有可能含有聊天记录的文件"""
    results = []
    
    # 1. 扫描备份文件
    if os.path.isdir(BACKUP_DIR):
        for item in os.listdir(BACKUP_DIR):
            full = os.path.join(BACKUP_DIR, item)
            if os.path.isfile(full):
                size = os.path.getsize(full)
                results.append((full, size))
                log(f"  Backup file: {item} ({size/1024:.1f} KB)")
            elif os.path.isdir(full):
                for sub in os.listdir(full):
                    subfull = os.path.join(full, sub)
                    if os.path.isfile(subfull):
                        size = os.path.getsize(subfull)
                        results.append((subfull, size))
                        log(f"  Backup sub: {item}/{sub} ({size/1024:.1f} KB)")
    
    # 2. 扫描 collaborator-conversations 目录
    conv_dir = os.path.join(DATA_DIR, "collaborator-conversations")
    if os.path.isdir(conv_dir):
        for item in os.listdir(conv_dir):
            full = os.path.join(conv_dir, item)
            if os.path.isfile(full):
                size = os.path.getsize(full)
                results.append((full, size))
                log(f"  Conv file: {item} ({size/1024:.1f} KB)")
    
    # 3. 扫描 mobile-collaborator-replicas
    replica_dir = os.path.join(DATA_DIR, "mobile-collaborator-replicas")
    if os.path.isdir(replica_dir):
        for item in os.listdir(replica_dir):
            full = os.path.join(replica_dir, item)
            if os.path.isdir(full):
                log(f"  Replica dir: {item}/")
                for sub in os.listdir(full):
                    subfull = os.path.join(full, sub)
                    size = os.path.getsize(subfull) if os.path.isfile(subfull) else 0
                    log(f"    {sub} ({size/1024:.1f} KB)")
                    if os.path.isdir(subfull):
                        for s2 in os.listdir(subfull):
                            s2full = os.path.join(subfull, s2)
                            s2size = os.path.getsize(s2full) if os.path.isfile(s2full) else 0
                            log(f"      {s2} ({s2size/1024:.1f} KB)")
                            results.append((s2full, s2size))
    
    return results

def try_read_backup_files():
    """尝试解析备份文件找聊天记录"""
    if not os.path.isdir(BACKUP_DIR):
        log("No backup directory found")
        return []
    
    messages = []
    for item in os.listdir(BACKUP_DIR):
        full = os.path.join(BACKUP_DIR, item)
        if os.path.isdir(full):
            for sub in os.listdir(full):
                subfull = os.path.join(full, sub)
                if os.path.isfile(subfull):
                    try:
                        # 尝试作为 JSON 读取
                        with open(subfull, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        if isinstance(data, dict):
                            if 'messages' in data or 'content' in data or 'turns' in data:
                                log(f"  Found potential chat data in: {sub}")
                                log(f"  Keys: {list(data.keys())[:10]}")
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        # 可能是加密的或二进制的
                        try:
                            with open(subfull, 'rb') as f:
                                header = f.read(32)
                            log(f"  Binary file: {sub}, header: {header[:16].hex()}")
                        except:
                            pass
    
    return messages

def main():
    log("=" * 60)
    log("Aru Auto Sync - Full Scan Started")
    log("=" * 60)
    
    # 第一步：扫描所有可用数据
    log("\n--- Phase 1: Scanning Aru data directory ---")
    files = scan_for_conversation_data()
    log(f"\nTotal files found: {len(files)}")
    
    # 第二步：尝试解析备份
    log("\n--- Phase 2: Trying to parse backup files ---")
    msgs = try_read_backup_files()
    
    # 第三步：报告现有数据库状态
    log("\n--- Phase 3: Current DB status ---")
    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM messages;")
    total = cur.fetchone()[0]
    log(f"Total messages in DB: {total}")
    
    cur.execute("SELECT c.id, c.title, count(m.id) FROM conversations c LEFT JOIN messages m ON m.conversation_id = c.id GROUP BY c.id, c.title;")
    for row in cur.fetchall():
        log(f"  Conv {row[0][:8]}... '{row[1]}': {row[2]} msgs")
    
    cur.close()
    conn.close()
    
    log("\n=== Scan Complete ===")

if __name__ == '__main__':
    main()
