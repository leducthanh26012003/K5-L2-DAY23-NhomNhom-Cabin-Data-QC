"""Thử TODO-5 trên 5 frame SAI cố ý và 5 frame ĐÚNG (toạ độ giả, không dùng ảnh).

Chạy:  python src/thu_todo5.py   -> bộ SAI phải ra 5 cờ, bộ ĐÚNG phải ra 0 cờ.
"""
import sys, os
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kiem_cabin as K
from cabin_chuan import SKELETON

# Một mặt chuẩn: mỗi skeleton đặt quanh một x tâm, trái ảnh < phải ảnh
TAM = {"longmaytrai": 580, "longmayphai": 710, "songmui": 645, "mattrai": 590,
       "matphai": 700, "moingoai": 645, "moitrong": 645}
Y = {"longmaytrai": 300, "longmayphai": 300, "songmui": 360, "mattrai": 330,
     "matphai": 330, "moingoai": 430, "moitrong": 430}

def mat_chuan():
    out = []
    for sk, ps in SKELETON.items():
        for k, p in enumerate(ps):
            out.append(dict(group="F1", skeleton=sk, point_id=str(p),
                            x=f"{TAM[sk] - 15 + 30 * k / max(len(ps) - 1, 1):.1f}", y=str(Y[sk]),
                            occluded="0", outside="0"))
    return out

def dat(ds, pid, **kw):
    for d in ds:
        if d["point_id"] == str(pid):
            d.update(kw)
    return ds

def doi_x(ds, a, b):  # tráo toạ độ hai skeleton
    xa = [d["x"] for d in ds if d["skeleton"] == a]; xb = [d["x"] for d in ds if d["skeleton"] == b]
    ia = ib = 0
    for d in ds:
        if d["skeleton"] == a: d["x"] = xb[ia]; ia += 1
        elif d["skeleton"] == b: d["x"] = xa[ib]; ib += 1
    return ds

def dich(ds, dx):
    for d in ds: d["x"] = f"{float(d['x']) + dx:.1f}"
    return ds

SAI = {
    "S1 tráo mắt trái/phải":          lambda: doi_x(mat_chuan(), "mattrai", "matphai"),
    "S2 tráo lông mày trái/phải":     lambda: doi_x(mat_chuan(), "longmaytrai", "longmayphai"),
    "S3 Point ID 20 lặp, thiếu 21":   lambda: dat(mat_chuan(), 21, point_id="20"),
    "S4 điểm 33 occluded=1+outside=1": lambda: dat(mat_chuan(), 33, occluded="1", outside="1"),
    "S5 thiếu cả skeleton matphai":   lambda: [d for d in mat_chuan() if d["skeleton"] != "matphai"],
}
DUNG = {
    "D1 mặt chuẩn":                       mat_chuan,
    "D2 điểm 27 chỉ occluded=1 (bị che)": lambda: dat(mat_chuan(), 27, occluded="1"),
    "D3 điểm 5 chỉ outside=1, x trống":   lambda: dat(mat_chuan(), 5, outside="1", x="", y=""),
    "D4 cả mặt dịch sang phải 200px":     lambda: dich(mat_chuan(), 200),
    "D5 mắt nhắm: 2 mắt sát nhau":        lambda: dat(dat(mat_chuan(), 14, x="630"), 29, x="660"),
}

for ten_bo, bo in (("SAI", SAI), ("ĐÚNG", DUNG)):
    tong = 0
    for ten, tao in bo.items():
        K.FLAGS.clear()
        L = {"frames": {"t": [{"frame": "0"}]}, "diem": defaultdict(list, {("t", 0): tao()})}
        K.todo5_bai3_cau_truc(L)
        tong += len(K.FLAGS)
        print(f"[{ten_bo}] {ten:38s} -> {len(K.FLAGS)} cờ " + "; ".join(f["quy_tac"] for f in K.FLAGS))
    print(f"== Bộ {ten_bo}: {tong} cờ\n")
