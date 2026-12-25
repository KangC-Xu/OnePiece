"""用带有倾斜、噪声和离群点的合成点云演示台阶高度测量。"""
from pathlib import Path
import numpy as np

REFERENCE_UM = np.array([0., 50., 80., 110.])
PITCH_MM = 0.02
# 把截取边界放在相邻两列采样点之间，避免 float32 落盘改变选区。
EDGE_MM = 6.5 * PITCH_MM


def make_cloud(seed=17, noise_um=1.0, outliers=0.01, slope=(0.003, -0.002)):
    """生成 601 × 321 的表面采样，三列依次为 x、y、z，单位 mm。"""
    if noise_um < 0 or not 0 <= outliers < 1:
        raise ValueError("invalid noise or outlier fraction")
    ix, iy = np.meshgrid(np.arange(601), np.arange(321))
    x, y = ix.ravel() * PITCH_MM, iy.ravel() * PITCH_MM
    level = np.minimum(ix.ravel() // 150, 3)
    rng = np.random.default_rng(seed)
    error = rng.normal(0., noise_um, len(x))
    bad = rng.choice(len(x), int(len(x) * outliers), replace=False)
    error[bad] += rng.choice([-100., 100.], len(bad))
    z = x * slope[0] + y * slope[1] + (REFERENCE_UM[level] + error) / 1000
    return np.column_stack((x, y, z))


def measure(cloud):
    """只适用于本示例的台阶位置。先拟合基准面，再统计各平台到基准的垂直高度。"""
    xyz = np.asarray(cloud, dtype=float)
    if xyz.ndim != 2 or xyz.shape[1] != 3:
        raise ValueError("expected an N by 3 array")
    x, y, z = xyz[np.isfinite(xyz).all(axis=1)].T
    regions = [(x > left + EDGE_MM) & (x < left + 3.0 - EDGE_MM)
               for left in (0., 3., 6., 9.)]
    if any(mask.sum() < 50 for mask in regions):
        raise ValueError("missing terrace or too few samples")
    design = np.column_stack((x, y, np.ones_like(z)))
    keep = regions[0]
    # 只用第一个台面确定倾斜量。按中位绝对偏差剔除粗差后重新拟合。
    for _ in range(5):
        if keep.sum() < 50:
            raise ValueError("too few reference samples")
        coef, _, rank, _ = np.linalg.lstsq(design[keep], z[keep], rcond=None)
        if rank != 3:
            raise ValueError("reference points must span a plane")
        residual = z - design @ coef
        center = np.median(residual[keep])
        mad = np.median(np.abs(residual[keep] - center))
        next_keep = regions[0] & (np.abs(residual - center) <= max(4 * 1.4826 * mad, 1e-9))
        if np.array_equal(next_keep, keep):
            break
        keep = next_keep
    levels = np.array([np.median(residual[m]) for m in regions])
    return (levels[1:] - levels[0]) * 1000


def write_pcd(path, cloud):
    """写入三个小端 float32 字段，保留规则网格的采样顺序。"""
    xyz = np.asarray(cloud, dtype="<f4")
    if xyz.ndim != 2 or xyz.shape[1] != 3 or not len(xyz) or not np.isfinite(xyz).all():
        raise ValueError("expected finite XYZ points")
    header = (f"VERSION 0.7\nFIELDS x y z\nSIZE 4 4 4\nTYPE F F F\nCOUNT 1 1 1\n"
              f"WIDTH {len(xyz)}\nHEIGHT 1\nVIEWPOINT 0 0 0 1 0 0 0\n"
              f"POINTS {len(xyz)}\nDATA binary\n")
    with Path(path).open("xb") as f:
        f.write(header.encode("ascii"))
        f.write(xyz.tobytes())


if __name__ == "__main__":
    xyz = make_cloud()
    result = measure(xyz)
    print(f"{len(xyz):,} synthetic points | coordinates in mm")
    print("reference_um  estimate_um  error_um")
    for expected, actual in zip(REFERENCE_UM[1:], result):
        print(f"{expected:12.0f} {actual:12.3f} {actual-expected:+9.3f}")
    if not Path("steps.pcd").exists():
        write_pcd("steps.pcd", xyz)
        print("Wrote steps.pcd")
    else:
        print("Kept existing steps.pcd. Results above use a fresh in-memory sample.")
