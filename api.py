import os
import uuid
from datetime import datetime, timedelta

import pandas as pd

from utils.db_helper import (
    init_db,
    add_item,
    get_all_items,
    get_item_by_id,
    search_items,
    resolve_item,
    delete_item,
    get_stats,
    get_all_colors,
    get_all_shapes,
)
from utils.image_analyzer import analyze_image

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")


def ensure_ready():
    init_db()
    os.makedirs(UPLOAD_DIR, exist_ok=True)


def add_lost_item(name: str, contact: str, description: str, uploaded_file) -> int:
    return _add_item("lost", name, contact, description, uploaded_file)


def add_found_item(name: str, contact: str, description: str, uploaded_file) -> int:
    return _add_item("found", name, contact, description, uploaded_file)


def _add_item(item_type: str, name: str, contact: str, description: str, uploaded_file) -> int:
    ensure_ready()
    image_path = ""
    analysis = {"color": "", "shape": "", "extracted_text": "", "category": ""}

    if uploaded_file is not None:
        ext = os.path.splitext(uploaded_file.name)[1] or ".png"
        filename = f"{uuid.uuid4().hex}{ext}"
        image_path = os.path.join(UPLOAD_DIR, filename)
        with open(image_path, "wb") as f:
            f.write(uploaded_file.read())
        analysis = analyze_image(image_path)

    data = {
        "item_type": item_type,
        "name": name,
        "category": analysis.get("category", ""),
        "color": analysis.get("color", ""),
        "shape": analysis.get("shape", ""),
        "extracted_text": analysis.get("extracted_text", ""),
        "contact_info": contact,
        "description": description,
        "image_path": image_path,
    }
    return add_item(data)


def get_dashboard_data() -> dict:
    ensure_ready()
    stats = get_stats()
    recent_lost = get_all_items(item_type="lost")[:5]
    recent_found = get_all_items(item_type="found")[:5]
    return {
        "stats": stats,
        "recent_lost": recent_lost,
        "recent_found": recent_found,
    }


def get_filter_options():
    ensure_ready()
    colors = get_all_colors()
    shapes = get_all_shapes()
    return {"colors": colors, "shapes": shapes}


def match_items(item_id: int):
    """Find potential matches for a given item."""
    ensure_ready()
    item = get_item_by_id(item_id)
    if not item:
        return []
    opposite = "found" if item["item_type"] == "lost" else "lost"
    candidates = get_all_items(item_type=opposite)

    scored = []
    for c in candidates:
        score = 0
        if c["color"] and item["color"] and c["color"] == item["color"]:
            score += 30
        if c["category"] and item["category"] and c["category"] == item["category"]:
            score += 20
        if c["extracted_text"] and item["extracted_text"]:
            common = set(item["extracted_text"].split("，")) & set(
                c["extracted_text"].split("，")
            )
            score += len(common) * 15
        scored.append((c, score))
    scored.sort(key=lambda x: x[1], reverse=True)
    return [s[0] for s in scored if s[1] > 0][:10]


def export_items_excel():
    ensure_ready()
    items = get_all_items()
    if not items:
        return None

    df = pd.DataFrame(items)
    column_map = {
        "id": "ID",
        "name": "物品名称",
        "item_type": "类型",
        "category": "类别",
        "color": "颜色",
        "shape": "形状",
        "extracted_text": "识别文字",
        "contact_info": "联系方式",
        "description": "描述",
        "image_path": "图片路径",
        "is_resolved": "状态",
        "created_at": "创建时间",
    }
    df = df.rename(columns={k: v for k, v in column_map.items() if k in df.columns})
    ordered = [c for c in column_map.values() if c in df.columns]
    df = df[ordered]

    if "类型" in df.columns:
        df["类型"] = df["类型"].map({"lost": "失物", "found": "招领"})
    if "状态" in df.columns:
        df["状态"] = df["状态"].map({0: "待处理", 1: "已解决"})

    filepath = os.path.join(UPLOAD_DIR, "export_report.xlsx")
    df.to_excel(filepath, index=False, engine="openpyxl")
    return filepath


def get_chart_data():
    ensure_ready()
    items = get_all_items()

    color_counts: dict[str, int] = {}
    shape_counts: dict[str, int] = {}
    for item in items:
        c = item["color"] or "未知"
        s = item["shape"] or "未知"
        color_counts[c] = color_counts.get(c, 0) + 1
        shape_counts[s] = shape_counts.get(s, 0) + 1

    today = datetime.now().date()
    days = [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]
    daily_lost = {d: 0 for d in days}
    daily_found = {d: 0 for d in days}
    for item in items:
        if item["created_at"]:
            d = item["created_at"][:10]
            if d in daily_lost:
                if item["item_type"] == "lost":
                    daily_lost[d] += 1
                else:
                    daily_found[d] += 1

    return {
        "color_counts": color_counts,
        "shape_counts": shape_counts,
        "days": days,
        "daily_lost": list(daily_lost.values()),
        "daily_found": list(daily_found.values()),
    }
