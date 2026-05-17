import cv2
import numpy as np
from PIL import Image

COLOR_NAMES = {
    "red": "红色",
    "blue": "蓝色",
    "green": "绿色",
    "black": "黑色",
    "white": "白色",
    "gray": "灰色",
    "yellow": "黄色",
    "purple": "紫色",
    "brown": "棕色",
    "pink": "粉色",
    "orange": "橙色",
}

ENG_COLOR_MAP = {
    (0, 10): "red", (10, 25): "orange", (25, 35): "yellow",
    (35, 85): "green", (85, 100): "blue", (100, 130): "purple",
    (130, 160): "pink", (160, 180): "red",
}

CATEGORY_KEYWORDS = {
    "证件": ["学生证", "身份证", "校园卡", "一卡通", "银行卡", "公交卡", "卡号"],
    "电子设备": ["手机", "电脑", "平板", "耳机", "充电", "iPad", "iPhone", "笔记本"],
    "衣物": ["外套", "衬衫", "T恤", "裤子", "帽子", "围巾", "手套", "鞋"],
    "书籍": ["教材", "课本", "笔记", "书", "卷", "论文"],
    "钥匙": ["钥匙", "钥匙串", "门禁"],
    "水杯": ["保温杯", "水杯", "水瓶", "杯子"],
    "雨伞": ["雨伞", "伞", "遮阳伞"],
    "包": ["书包", "背包", "手提包", "钱包", "挎包"],
    "文具": ["笔", "文具", "计算器", "文具盒"],
    "其他": [],
}


def extract_shape(image_path: str) -> str:
    img = cv2.imread(image_path)
    if img is None:
        return "未知"
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return "未知"
    contours = sorted(contours, key=cv2.contourArea, reverse=True)
    largest = contours[0]
    area = cv2.contourArea(largest)
    if area < 300:
        return "未知"
    perimeter = cv2.arcLength(largest, True)
    if perimeter < 1:
        return "未知"
    circularity = 4 * np.pi * area / (perimeter * perimeter)
    if circularity > 0.75:
        if len(largest) >= 5:
            ellipse = cv2.fitEllipse(largest)
            (_, _), (ma, MA), _ = ellipse
            ratio = min(ma, MA) / max(ma, MA) if max(ma, MA) > 0 else 1
            return "圆形" if ratio > 0.8 else "椭圆形"
        return "圆形"
    approx = cv2.approxPolyDP(largest, 0.04 * perimeter, True)
    vertices = len(approx)
    if vertices == 3:
        return "三角形"
    elif vertices == 4:
        x, y, w, h = cv2.boundingRect(approx)
        ratio = float(w) / h if h > 0 else 1
        return "正方形" if 0.85 <= ratio <= 1.15 else "矩形"
    elif vertices >= 8 and circularity > 0.6:
        return "椭圆形"
    return "不规则形"


def extract_color(image_path: str) -> str:
    img = cv2.imread(image_path)
    if img is None:
        return "未知"
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    mean_s = float(s.mean())
    mean_v = float(v.mean())

    if mean_s < 25:
        if mean_v > 210:
            return "白色"
        elif mean_v < 60:
            return "黑色"
        else:
            return "灰色"

    saturated = (s > 50) & (v > 50)
    hues = h[saturated]
    if len(hues) < 100:
        return "灰色"

    hue_avg = int(hues.mean())
    for (lo, hi), eng in ENG_COLOR_MAP.items():
        if lo <= hue_avg < hi:
            return COLOR_NAMES.get(eng, "灰色")
    return "灰色"


def extract_text(image_path: str) -> str:
    try:
        from paddleocr import PaddleOCR
        ocr = PaddleOCR(lang="ch", show_log=False)
        result = ocr.ocr(image_path)
        if not result or not result[0]:
            return ""
        texts = [line[1][0] for line in result[0] if line[1][1] > 0.6]
        return "，".join(texts)
    except Exception:
        return ""


def infer_category(text: str, color: str) -> str:
    if text:
        for cat, keywords in CATEGORY_KEYWORDS.items():
            if cat == "其他":
                continue
            for kw in keywords:
                if kw in text:
                    return cat
    return "其他"


def analyze_image(image_path: str) -> dict:
    color = extract_color(image_path)
    shape = extract_shape(image_path)
    text = extract_text(image_path)
    category = infer_category(text, color)
    return {
        "color": color,
        "shape": shape,
        "extracted_text": text,
        "category": category,
    }
