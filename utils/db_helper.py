import sqlite3
import os

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database")
DB_PATH = os.path.join(DB_DIR, "lostfound.db")


def get_conn():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_type TEXT NOT NULL,
            name TEXT NOT NULL,
            category TEXT DEFAULT '',
            color TEXT DEFAULT '',
            shape TEXT DEFAULT '',
            extracted_text TEXT DEFAULT '',
            contact_info TEXT DEFAULT '',
            description TEXT DEFAULT '',
            image_path TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_resolved INTEGER DEFAULT 0
        )
        """
    )
    try:
        conn.execute("ALTER TABLE items ADD COLUMN shape TEXT DEFAULT ''")
    except sqlite3.OperationalError:
        pass
    conn.commit()
    conn.close()


def add_item(data: dict) -> int:
    conn = get_conn()
    cur = conn.execute(
        """INSERT INTO items (item_type, name, category, color, shape, extracted_text,
           contact_info, description, image_path)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            data["item_type"],
            data["name"],
            data.get("category", ""),
            data.get("color", ""),
            data.get("shape", ""),
            data.get("extracted_text", ""),
            data.get("contact_info", ""),
            data.get("description", ""),
            data.get("image_path", ""),
        ),
    )
    conn.commit()
    item_id = cur.lastrowid
    conn.close()
    return item_id


def get_all_items(item_type=None, color=None, shape=None, resolved_only=False):
    conn = get_conn()
    parts = ["SELECT * FROM items WHERE 1=1"]
    params = []
    if item_type:
        parts.append("AND item_type = ?")
        params.append(item_type)
    if color:
        parts.append("AND color = ?")
        params.append(color)
    if shape:
        parts.append("AND shape = ?")
        params.append(shape)
    if resolved_only:
        parts.append("AND is_resolved = 1")
    parts.append("ORDER BY created_at DESC")
    rows = conn.execute(" ".join(parts), params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_item_by_id(item_id: int):
    conn = get_conn()
    row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def search_items(query: str, item_type=None, color=None, shape=None):
    conn = get_conn()
    like = f"%{query}%"
    sql = """SELECT * FROM items WHERE
             (name LIKE ? OR color LIKE ? OR extracted_text LIKE ?
              OR description LIKE ? OR category LIKE ?)"""
    params = [like, like, like, like, like]
    if item_type:
        sql += " AND item_type = ?"
        params.append(item_type)
    if color:
        sql += " AND color = ?"
        params.append(color)
    if shape:
        sql += " AND shape = ?"
        params.append(shape)
    sql += " ORDER BY created_at DESC"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def resolve_item(item_id: int):
    conn = get_conn()
    conn.execute("UPDATE items SET is_resolved = 1 WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()


def delete_item(item_id: int):
    conn = get_conn()
    row = conn.execute("SELECT image_path FROM items WHERE id = ?", (item_id,)).fetchone()
    if row and row["image_path"] and os.path.exists(row["image_path"]):
        os.remove(row["image_path"])
    conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()


def get_all_colors():
    conn = get_conn()
    rows = conn.execute(
        "SELECT DISTINCT color FROM items WHERE color != '' AND color != '未知' ORDER BY color"
    ).fetchall()
    conn.close()
    return [r["color"] for r in rows]


def get_all_shapes():
    conn = get_conn()
    rows = conn.execute(
        "SELECT DISTINCT shape FROM items WHERE shape != '' AND shape != '未知' ORDER BY shape"
    ).fetchall()
    conn.close()
    return [r["shape"] for r in rows]


def get_stats():
    conn = get_conn()
    total_lost = conn.execute(
        "SELECT COUNT(*) FROM items WHERE item_type='lost'"
    ).fetchone()[0]
    total_found = conn.execute(
        "SELECT COUNT(*) FROM items WHERE item_type='found'"
    ).fetchone()[0]
    resolved = conn.execute(
        "SELECT COUNT(*) FROM items WHERE is_resolved=1"
    ).fetchone()[0]
    conn.close()
    return {"total_lost": total_lost, "total_found": total_found, "resolved": resolved}
