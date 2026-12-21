import json
import os

DUMP_DIR = "/root/1212/data/aru_dump"
os.makedirs(DUMP_DIR, exist_ok=True)

def save_page(page_idx, data):
    file_path = os.path.join(DUMP_DIR, f"page_{page_idx:04d}.json")
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Saved {file_path}")

print("Dump helper ready")
