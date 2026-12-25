"""从合成圆的灰度过渡估计圆心，使用独立的仿射标定把像素转换到毫米。"""
import cv2
import numpy as np

CENTER = (141.35, 112.70)
RADIUS = 58.6


def render(center=CENTER, radius=RADIUS, seed=42, noise=3.0):
    """以像素中心为整数坐标，生成一幅边缘带过渡的亮圆图。"""
    y, x = np.indices((240, 320))
    distance = np.hypot(x - center[0], y - center[1])
    intensity = 28 + 200 * np.clip(radius + 0.5 - distance, 0, 1)
    pixels = cv2.GaussianBlur(intensity, (9, 9), 1.45)
    pixels += np.random.default_rng(seed).normal(0, noise, pixels.shape)
    return np.clip(np.rint(pixels), 0, 255).astype(np.uint8)


def fit_circle(image):
    """假定视野内有一个完整的亮圆，使用固定的半高灰度 128。"""
    if image.ndim != 2 or image.dtype != np.uint8:
        raise ValueError("expected a grayscale uint8 image")
    _, mask = cv2.threshold(image, 128, 255, cv2.THRESH_BINARY)
    found = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    contours = found[0]
    if not contours:
        raise ValueError("no bright target")
    contour = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(contour)
    if min(w, h) < 20 or x < 2 or y < 2 or x + w >= image.shape[1] - 1 or y + h >= image.shape[0] - 1:
        raise ValueError("target too small or clipped")
    # 在初始中心周围沿 360 条射线取样，线性插值估计亚像素边缘。
    coarse, radius = cv2.minEnclosingCircle(contour)
    angles = np.arange(360) * (np.pi / 180)
    directions = np.column_stack([np.cos(angles), np.sin(angles)])
    radii = radius + np.arange(-5, 5.01, 0.25)
    coords = np.array(coarse) + directions[:, None, :] * radii[None, :, None]
    profiles = cv2.remap(image.astype(np.float32), coords.astype(np.float32), None,
                         cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    crossings = (profiles[:, :-1] >= 128) & (profiles[:, 1:] < 128)
    valid = np.flatnonzero(crossings.sum(axis=1) == 1)
    if len(valid) < 300:
        raise ValueError("not enough valid crossings")
    k = crossings[valid].argmax(axis=1)
    left, right = profiles[valid, k], profiles[valid, k + 1]
    edge = radii[k] + 0.25 * (left - 128) / (left - right)
    points = np.array(coarse) + directions[valid] * edge[:, None]
    # 先在局部坐标中拟合，再检查圆度，避免把任意闭合轮廓当作圆。
    offset = points.mean(axis=0)
    local = points - offset
    a = np.column_stack([2 * local, np.ones(len(local))])
    coeff, _, rank, _ = np.linalg.lstsq(a, np.sum(local ** 2, axis=1), rcond=None)
    center = offset + coeff[:2]
    distances = np.linalg.norm(points - center, axis=1)
    if rank != 3 or distances.std() > 0.4:
        raise ValueError("inconsistent circle")
    return center, float(distances.mean())


def calibrate(pixels, millimeters):
    """每行都必须来自同一个物理点。拒绝共线输入和无效目标坐标。"""
    src, dst = np.asarray(pixels, float), np.asarray(millimeters, float)
    if (src.ndim != 2 or src.shape[1] != 2 or src.shape != dst.shape or
            len(src) < 3 or not np.isfinite([src, dst]).all()):
        raise ValueError("expected matching finite N by 2 arrays")
    design = np.column_stack([src, np.ones(len(src))])
    transform, _, rank, _ = np.linalg.lstsq(design, dst, rcond=None)
    if rank != 3 or np.linalg.matrix_rank(transform[:2]) < 2:
        raise ValueError("degenerate calibration")
    return transform


if __name__ == "__main__":
    center, radius = fit_circle(render())
    pixels = [[0, 0], [300, 0], [0, 200], [300, 200]]
    mm = [[2, 5], [5, 5], [2, 3], [5, 3]]
    position = np.r_[center, 1.] @ calibrate(pixels, mm)
    print("center (px)", center.round(4), "radius (px)", round(radius, 4))
    print("center error (px)", round(float(np.linalg.norm(center - CENTER)), 5))
    print("position (mm)", position.round(5))
