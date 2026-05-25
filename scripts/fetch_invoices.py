#!/usr/bin/env python3
"""
fetch_invoices.py — 从邮箱 IMAP 下载发票附件
读取 ../config.yaml 获取邮箱账号、路径、关键词等配置
"""

import imaplib
import email
import os
import re
import sys
from email.header import decode_header
from datetime import datetime, timedelta
from pathlib import Path

# ── 读取配置 ────────────────────────────────────────────────
try:
    import yaml
except ImportError:
    print("请先安装依赖: pip install pyyaml")
    sys.exit(1)

CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"
if not CONFIG_PATH.exists():
    print(f"找不到配置文件: {CONFIG_PATH}")
    sys.exit(1)

with open(CONFIG_PATH, encoding="utf-8") as f:
    cfg = yaml.safe_load(f)

IMAP_HOST   = cfg["email"]["host"]
IMAP_PORT   = cfg["email"]["port"]
EMAIL_USER  = cfg["email"]["user"]
EMAIL_PASS  = cfg["email"]["password"]
DAYS_BACK   = cfg["email"].get("days_back", 31)
SAVE_DIR    = Path(cfg["paths"]["download_temp"]).expanduser()
KEYWORDS    = cfg["filter"]["keywords"]
KEEP_EXTS   = set(cfg["filter"]["keep_extensions"])

# ── 工具函数 ────────────────────────────────────────────────

def decode_str(s: str) -> str:
    parts = decode_header(s)
    result = ""
    for b, charset in parts:
        if isinstance(b, bytes):
            result += b.decode(charset or "utf-8", errors="replace")
        else:
            result += str(b)
    return result

def is_invoice_related(text: str) -> bool:
    text_lower = text.lower()
    return any(k.lower() in text_lower for k in KEYWORDS)

def safe_dirname(s: str) -> str:
    return re.sub(r'[\\/:*?"<>|]', "_", s)[:50]

# ── 主流程 ──────────────────────────────────────────────────

def main():
    SAVE_DIR.mkdir(parents=True, exist_ok=True)

    print(f"连接 {IMAP_HOST}:{IMAP_PORT} ...")
    mail = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT)
    mail.login(EMAIL_USER, EMAIL_PASS)
    mail.select("INBOX")

    since = (datetime.now() - timedelta(days=DAYS_BACK)).strftime("%d-%b-%Y")
    _, data = mail.search(None, f'(SINCE "{since}")')
    uids = data[0].split()
    print(f"共找到 {len(uids)} 封邮件，开始筛选发票...")

    saved_count = 0
    for uid in uids:
        _, msg_data = mail.fetch(uid, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])
        subject  = decode_str(msg.get("Subject", "无主题"))
        date_str = msg.get("Date", "")[:16].strip().replace(" ", "_").replace(":", "-")

        has_kw  = is_invoice_related(subject)
        has_att = False
        for part in msg.walk():
            fname = part.get_filename()
            if fname and is_invoice_related(decode_str(fname)):
                has_att = True
                break

        if not (has_kw or has_att):
            continue

        folder = SAVE_DIR / f"{date_str}_{safe_dirname(subject)}"
        folder.mkdir(parents=True, exist_ok=True)

        for part in msg.walk():
            fname = part.get_filename()
            if not fname:
                continue
            fname   = decode_str(fname)
            ext     = Path(fname).suffix.lower()
            payload = part.get_payload(decode=True)
            if payload and (ext in KEEP_EXTS or is_invoice_related(fname)):
                dest = folder / fname
                dest.write_bytes(payload)
                saved_count += 1
                print(f"  保存: {dest.name}")

    mail.logout()
    print(f"\n✅ 完成，共下载 {saved_count} 个附件到 {SAVE_DIR}")

if __name__ == "__main__":
    main()
