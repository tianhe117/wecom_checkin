"""Bark location summaries and short-lived screenshot links."""
import math

from itsdangerous import URLSafeTimedSerializer


IMAGE_MAX_AGE = 24 * 60 * 60


def screenshot_signer(secret):
    return URLSafeTimedSerializer(secret, salt="bark-screenshot-v1")


def latest_point(location):
    points = (location or {}).get("providers", {}).values()
    return min(points, key=lambda point: point["age_seconds"], default=None)


def distance_m(a, b):
    lat1, lat2 = math.radians(a["latitude"]), math.radians(b["latitude"])
    delta_lon = math.radians(b["longitude"] - a["longitude"])
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
    return 2 * 6371000 * math.asin(min(1, math.sqrt(h)))


def location_summary(point, previous):
    accuracy = point["accuracy_m"]
    precision = f"±{accuracy:g}米" if accuracy is not None else "未知"
    seconds = int(point["age_seconds"])
    age = f"{seconds}秒前"
    if seconds >= 60:
        age += f"（{round(seconds / 60, 1):g}分钟前）"
    lines = [f"当前位置：{point['longitude']}, {point['latitude']}",
             f"精度：{precision}", f"采集时间：{age}"]
    if previous:
        lines.append(f"上次位置距离：{distance_m(point, previous):.0f}米")
    return "\n".join(lines)
