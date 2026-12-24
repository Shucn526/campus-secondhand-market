#!/usr/bin/env python3
"""浙江工业大学之江学院 · 校园二手交易平台后端服务（仅使用 Python 标准库）。"""

import argparse
import json
import os
import re
import sqlite3
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
SQL_DIR = ROOT / "sql"
DB = Path(os.environ.get("COURSE_DB", ROOT / "data.db"))
MAX_BODY_BYTES = 1024 * 1024
DEFAULT_PORT = 8200 + int(CONFIG["id"])

RECORD_FIELDS = [
    "title",
    "person",
    "category",
    "status",
    "date",
    "value",
    "note",
    "condition_level",
    "original_price",
    "location",
    "contact",
]
BLOCKED_STATIC_SUFFIXES = {".db", ".db-wal", ".db-shm", ".pid", ".log", ".sqlite3"}


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


def is_valid_date(value: str) -> bool:
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def migrate_records_table(conn: sqlite3.Connection) -> None:
    existing = {row["name"] for row in conn.execute("PRAGMA table_info(records)")}
    additions = {
        "condition_level": "TEXT DEFAULT '九成新'",
        "original_price": "REAL DEFAULT 0",
        "location": "TEXT DEFAULT '校内当面交易'",
        "contact": "TEXT DEFAULT ''",
        "views": "INTEGER NOT NULL DEFAULT 0",
        "updated_at": "TEXT DEFAULT ''",
    }
    for column, ddl in additions.items():
        if column not in existing:
            conn.execute(f"ALTER TABLE records ADD COLUMN {column} {ddl}")
    conn.execute(
        "UPDATE records SET updated_at = COALESCE(created_at, datetime('now')) "
        "WHERE updated_at IS NULL OR updated_at = ''"
    )


def init_db() -> None:
    DB.parent.mkdir(parents=True, exist_ok=True)
    with connect() as conn:
        conn.execute("PRAGMA journal_mode = WAL")
        conn.executescript((SQL_DIR / "01_schema.sql").read_text(encoding="utf-8"))
        migrate_records_table(conn)
        record_count = conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]
        if record_count == 0:
            conn.executescript((SQL_DIR / "02_init_data.sql").read_text(encoding="utf-8"))
        else:
            for index, name in enumerate(CONFIG["categories"], 1):
                conn.execute(
                    "INSERT OR IGNORE INTO categories(name, sort_order, enabled) VALUES(?,?,1)",
                    (name, index),
                )


def log_action(
    conn: sqlite3.Connection,
    action: str,
    target_code: str = "",
    detail: str = "",
    operator: str = "系统管理员",
) -> None:
    conn.execute(
        "INSERT INTO operation_logs(action, target_code, detail, operator) VALUES (?,?,?,?)",
        (action, target_code, detail, operator),
    )


def row_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    return dict(row) if row is not None else None


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, data: Any, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length > MAX_BODY_BYTES:
            raise ValueError("请求体超过 1MB 限制")
        raw = self.rfile.read(length) if length else b"{}"
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("请求体必须为 JSON 对象")
        return data

    def validate_record(self, data: dict[str, Any]) -> dict[str, Any]:
        record = {key: data.get(key, "") for key in RECORD_FIELDS}
        record["title"] = str(record["title"]).strip()
        record["person"] = str(record["person"]).strip()
        record["note"] = str(record["note"] or "").strip()
        record["location"] = str(record["location"] or "校内当面交易").strip()
        record["contact"] = str(record["contact"] or "").strip()
        record["condition_level"] = str(record["condition_level"] or CONFIG["conditions"][1])
        record["category"] = str(record["category"] or CONFIG["categories"][0])
        record["status"] = str(record["status"] or CONFIG["statuses"][0])
        record["date"] = str(record["date"] or datetime.now().strftime("%Y-%m-%d"))

        if not record["title"] or not record["person"]:
            raise ValueError("物品名称和发布同学不能为空")
        if len(record["title"]) > 80 or len(record["person"]) > 40:
            raise ValueError("物品名称或发布同学长度超限")
        if record["category"] not in CONFIG["categories"]:
            raise ValueError("物品分类无效")
        if record["status"] not in CONFIG["statuses"]:
            raise ValueError("交易状态无效")
        if record["condition_level"] not in CONFIG["conditions"]:
            raise ValueError("物品成色无效")
        if not is_valid_date(record["date"]):
            raise ValueError("发布日期格式应为有效的 YYYY-MM-DD 日期")
        try:
            record["value"] = round(float(record["value"] or 0), 2)
            record["original_price"] = round(float(record["original_price"] or 0), 2)
        except (TypeError, ValueError) as exc:
            raise ValueError("价格必须为数字") from exc
        if record["value"] < 0 or record["original_price"] < 0:
            raise ValueError("价格不能小于 0")
        return record

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/api/status":
            with connect() as conn:
                tables = conn.execute(
                    "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                ).fetchone()[0]
            self.send_json(
                {
                    "project": CONFIG["name"],
                    "school": CONFIG["school"],
                    "database": DB.name,
                    "ready": True,
                    "tables": tables,
                    "mode": "sqlite",
                }
            )
            return

        if path == "/api/records":
            sql = "SELECT * FROM records WHERE 1=1"
            params: list[Any] = []
            keyword = (query.get("keyword") or [""])[0].strip()
            category = (query.get("category") or [""])[0].strip()
            status = (query.get("status") or [""])[0].strip()
            if keyword:
                sql += " AND (title LIKE ? OR person LIKE ? OR code LIKE ? OR note LIKE ?)"
                like = f"%{keyword}%"
                params.extend([like, like, like, like])
            if category and category != "all":
                sql += " AND category = ?"
                params.append(category)
            if status and status != "all":
                sql += " AND status = ?"
                params.append(status)
            sql += " ORDER BY id DESC"
            with connect() as conn:
                rows = [row_dict(row) for row in conn.execute(sql, params)]
            self.send_json({"records": rows})
            return

        if path == "/api/orders":
            with connect() as conn:
                rows = [
                    row_dict(row) for row in conn.execute("SELECT * FROM orders ORDER BY id DESC")
                ]
            self.send_json({"orders": rows})
            return

        if path == "/api/stats":
            with connect() as conn:
                summary = row_dict(conn.execute("SELECT * FROM v_trade_summary").fetchone()) or {}
                summary["order_count"] = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
                summary["completed_orders"] = conn.execute(
                    "SELECT COUNT(*) FROM orders WHERE status='已完成'"
                ).fetchone()[0]
                summary["turnover"] = round(
                    conn.execute(
                        "SELECT COALESCE(SUM(amount),0) FROM orders WHERE status='已完成'"
                    ).fetchone()[0],
                    2,
                )
                categories = [
                    row_dict(row) for row in conn.execute("SELECT * FROM v_category_stats")
                ]
                trend = [
                    row_dict(row)
                    for row in conn.execute(
                        "SELECT date, COUNT(*) AS count, ROUND(SUM(value),2) AS amount "
                        "FROM records GROUP BY date ORDER BY date ASC"
                    )
                ]
            self.send_json({"summary": summary, "categories": categories, "trend": trend})
            return

        if path == "/api/logs":
            with connect() as conn:
                rows = [
                    row_dict(row)
                    for row in conn.execute(
                        "SELECT * FROM operation_logs ORDER BY id DESC LIMIT 30"
                    )
                ]
            self.send_json({"logs": rows})
            return

        decoded_parts = Path(unquote(path)).parts
        blocked_hidden = any(
            part.startswith(".") for part in decoded_parts if part not in ("/", ".")
        )
        if blocked_hidden or Path(unquote(path)).suffix.lower() in BLOCKED_STATIC_SUFFIXES:
            self.send_error(404)
            return
        super().do_GET()

    def do_POST(self) -> None:
        path = urlparse(self.path).path

        if path == "/api/records":
            try:
                record = self.validate_record(self.read_json())
                with connect() as conn:
                    columns = ",".join(RECORD_FIELDS)
                    placeholders = ",".join(f":{key}" for key in RECORD_FIELDS)
                    cursor = conn.execute(
                        f"INSERT INTO records(code,{columns}) VALUES('',{placeholders})",
                        record,
                    )
                    new_id = cursor.lastrowid
                    code = f"{CONFIG['id']}-{1000 + new_id}"
                    conn.execute("UPDATE records SET code=? WHERE id=?", (code, new_id))
                    log_action(
                        conn,
                        "新增商品",
                        code,
                        f"发布《{record['title']}》，价格 {record['value']} 元",
                    )
                    row = row_dict(
                        conn.execute("SELECT * FROM records WHERE id=?", (new_id,)).fetchone()
                    )
                self.send_json({"record": row}, 201)
            except (ValueError, TypeError, KeyError, sqlite3.Error) as exc:
                self.send_json({"error": str(exc)}, 400)
            return

        view_match = re.fullmatch(r"/api/records/(\d+)/view", path)
        if view_match:
            record_id = int(view_match.group(1))
            with connect() as conn:
                conn.execute("UPDATE records SET views = views + 1 WHERE id=?", (record_id,))
                row = row_dict(
                    conn.execute("SELECT * FROM records WHERE id=?", (record_id,)).fetchone()
                )
            if not row:
                self.send_json({"error": "记录不存在"}, 404)
                return
            self.send_json({"record": row})
            return

        if path == "/api/orders":
            try:
                data = self.read_json()
                record_id = int(data.get("record_id", 0))
                buyer = str(data.get("buyer_name", "")).strip()
                if not buyer:
                    raise ValueError("买家姓名不能为空")
                with connect() as conn:
                    goods = row_dict(
                        conn.execute("SELECT * FROM records WHERE id=?", (record_id,)).fetchone()
                    )
                    if not goods:
                        raise ValueError("商品不存在")
                    if goods["status"] != "出售中":
                        raise ValueError("仅“出售中”状态的商品可下单交易")
                    amount = round(float(data.get("amount", goods["value"]) or 0), 2)
                    if amount < 0:
                        raise ValueError("成交金额不能小于 0")
                    order_date = str(data.get("order_date") or datetime.now().strftime("%Y-%m-%d"))
                    if not is_valid_date(order_date):
                        raise ValueError("下单日期格式应为有效的 YYYY-MM-DD 日期")
                    sequence = conn.execute("SELECT COALESCE(MAX(id),0)+1 FROM orders").fetchone()[
                        0
                    ]
                    order_no = f"DD{order_date.replace('-', '')}{sequence:04d}"
                    cursor = conn.execute(
                        "INSERT INTO orders("
                        "order_no,record_id,title,buyer_name,seller_name,amount,status,order_date,note"
                        ") VALUES(?,?,?,?,?,?,?,?,?)",
                        (
                            order_no,
                            record_id,
                            goods["title"],
                            buyer,
                            goods["person"],
                            amount,
                            "待确认",
                            order_date,
                            str(data.get("note", "")),
                        ),
                    )
                    log_action(
                        conn,
                        "创建订单",
                        goods["code"],
                        f"买家 {buyer} 下单《{goods['title']}》，订单号 {order_no}",
                    )
                    row = row_dict(
                        conn.execute(
                            "SELECT * FROM orders WHERE id=?", (cursor.lastrowid,)
                        ).fetchone()
                    )
                self.send_json({"order": row}, 201)
            except (ValueError, TypeError, KeyError, sqlite3.Error) as exc:
                self.send_json({"error": str(exc)}, 400)
            return

        self.send_json({"error": "接口不存在"}, 404)

    def do_PUT(self) -> None:
        path = urlparse(self.path).path
        record_match = re.fullmatch(r"/api/records/(\d+)", path)
        if record_match:
            record_id = int(record_match.group(1))
            try:
                record = self.validate_record(self.read_json())
                with connect() as conn:
                    assignments = ",".join(f"{key}=:{key}" for key in RECORD_FIELDS)
                    cursor = conn.execute(
                        f"UPDATE records SET {assignments}, "
                        "updated_at=datetime('now','localtime') WHERE id=:id",
                        {**record, "id": record_id},
                    )
                    row = (
                        row_dict(
                            conn.execute(
                                "SELECT * FROM records WHERE id=?", (record_id,)
                            ).fetchone()
                        )
                        if cursor.rowcount
                        else None
                    )
                    if row:
                        log_action(
                            conn,
                            "修改商品",
                            row["code"],
                            f"更新《{record['title']}》状态为 {record['status']}",
                        )
                if not row:
                    self.send_json({"error": "记录不存在"}, 404)
                    return
                self.send_json({"record": row})
            except (ValueError, TypeError, KeyError, sqlite3.Error) as exc:
                self.send_json({"error": str(exc)}, 400)
            return

        order_match = re.fullmatch(r"/api/orders/(\d+)", path)
        if order_match:
            order_id = int(order_match.group(1))
            try:
                data = self.read_json()
                status = str(data.get("status", ""))
                if status not in CONFIG["orderStatuses"]:
                    raise ValueError("订单状态无效")
                with connect() as conn:
                    cursor = conn.execute(
                        "UPDATE orders SET status=?, note=COALESCE(?, note) WHERE id=?",
                        (status, data.get("note"), order_id),
                    )
                    row = (
                        row_dict(
                            conn.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
                        )
                        if cursor.rowcount
                        else None
                    )
                    if row:
                        log_action(conn, "更新订单", row["order_no"], f"订单状态更新为 {status}")
                if not row:
                    self.send_json({"error": "订单不存在"}, 404)
                    return
                self.send_json({"order": row})
            except (ValueError, TypeError, KeyError, sqlite3.Error) as exc:
                self.send_json({"error": str(exc)}, 400)
            return

        self.send_json({"error": "接口不存在"}, 404)

    def do_DELETE(self) -> None:
        path = urlparse(self.path).path
        match = re.fullmatch(r"/api/records/(\d+)", path)
        if not match:
            self.send_json({"error": "接口不存在"}, 404)
            return
        record_id = int(match.group(1))
        with connect() as conn:
            row = conn.execute(
                "SELECT code, title FROM records WHERE id=?", (record_id,)
            ).fetchone()
            cursor = conn.execute("DELETE FROM records WHERE id=?", (record_id,))
            if row:
                log_action(conn, "删除商品", row["code"], f"删除记录《{row['title']}》")
        self.send_json({"deleted": cursor.rowcount})

    def log_message(self, fmt: str, *args: Any) -> None:
        if "/api/status" not in str(args[0] if args else ""):
            print(f"[HTTP] {self.client_address[0]} {fmt % args}")


def main() -> None:
    parser = argparse.ArgumentParser(description=CONFIG["name"])
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()

    init_db()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"{CONFIG['school']} · {CONFIG['name']}")
    print(f"服务地址: http://{args.host}:{args.port}/index.html")
    print(f"数据库文件: {DB}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
