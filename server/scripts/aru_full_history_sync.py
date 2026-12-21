#!/usr/bin/env python3
"""
自动化脚本：通过 Aru Self-Hosted API 逐页读取完整聊天历史，写入 1212 数据库。
后台运行：nohup python3 /root/1212/server/scripts/aru_full_history_sync.py &
"""
import json
import time
import urllib.request
import urllib.error
import ssl
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
import uuid
import sys
import os

DB_URI = "postgres://silvio:Xg1212!silvio@127.0.0.1:5432/db1212"

# Aru Self-Hosted API 配置
ARU_BASE = "http://127.0.0.1:12121"  # Aru 本地 API
CONVERSATION_ID = "EBDBDFBA-810A-485D-8BFD-3873970980F4"
COLLABORATOR_ID = "FAE0CF46-4BB7-4C33-A5C3-A7815B6FADB7"

LOG_FILE = "/root/1212/server/scripts/sync_history.log"

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(line + '\n')

def aru_api_call(endpoint, method="GET", data=None):
    """调用 Aru Self-Hosted API"""
    url = f"{ARU_BASE}{endpoint}"
    headers = {"Content-Type": "application/json"}
    
    if data:
        req = urllib.request.Request(url, data=json.dumps(data).encode(), headers=headers, method=method)
    else:
        req = urllib.request.Request(url, headers=headers, method=method)
    
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        log(f"API Error: {e}")
        return None

def parse_datetime(ts_str):
    """解析 Aru 时间格式"""
    if not ts_str:
        return datetime.now()
    try:
        # "2026-12-19 23:05:10 +08:00" 格式
        clean = ts_str.replace(' +', '+').replace(' -', '-')
        return datetime.fromisoformat(clean)
    except:
        try:
            return datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
        except:
            return datetime.now()

def main():
    log("=== Aru Full History Sync Started ===")
    
    conn = psycopg2.connect(DB_URI)
    cur = conn.cursor()
    
    # 确保对话存在
    conv_uuid = str(uuid.UUID(CONVERSATION_ID))
    cur.execute("""
        INSERT INTO conversations (id, user_id, title, created_at)
        VALUES (%s, 1, '你好呀 (Aru完整导入)', NOW())
        ON CONFLICT (id) DO UPDATE SET title = '你好呀 (Aru完整导入)';
    """, (conv_uuid,))
    conn.commit()
    
    # 先看看数据库里已有多少条这个对话的
    cur.execute("SELECT COUNT(*) FROM messages WHERE conversation_id = %s;", (conv_uuid,))
    existing_count = cur.fetchone()[0]
    log(f"Existing messages for this conversation: {existing_count}")
    
    # 从 Aru state.json 直接读取（本地文件，最快）
    state_path = '/var/lib/aru-selfhost/data/state.json'
    if os.path.exists(state_path):
        log("Reading from local state.json...")
        with open(state_path, 'r', encoding='utf-8') as f:
            state = json.load(f)
        
        # 查找所有对话数据
        conversations = state.get('conversations', [])
        log(f"Found {len(conversations)} conversations in state.json")
        
        # 查找消息
        messages = state.get('messages', [])
        log(f"Found {len(messages)} messages in state.json")
        
        # 查找 turns
        turns = state.get('conversationTurns', [])
        log(f"Found {len(turns)} turns in state.json")
        
        # 打印 state.json 的顶级 keys
        log(f"State.json top-level keys: {list(state.keys())}")
        
        # 看看有没有 chatHistory 或��似的
        for key in state.keys():
            val = state[key]
            if isinstance(val, list):
                log(f"  key '{key}': list of {len(val)} items")
            elif isinstance(val, dict):
                log(f"  key '{key}': dict with {len(val)} keys")
            else:
                log(f"  key '{key}': {type(val).__name__}")
    
    # 现在尝试从文件系统找更多数据
    data_dir = '/var/lib/aru-selfhost/data'
    log(f"Scanning {data_dir}...")
    for item in sorted(os.listdir(data_dir)):
        full_path = os.path.join(data_dir, item)
        if os.path.isfile(full_path):
            size_kb = os.path.getsize(full_path) / 1024
            log(f"  FILE: {item} ({size_kb:.1f} KB)")
        elif os.path.isdir(full_path):
            sub_count = len(os.listdir(full_path))
            log(f"  DIR: {item}/ ({sub_count} items)")
    
    cur.close()
    conn.close()
    log("=== Phase 1 Scan Complete ===")

if __name__ == '__main__':
    main()
