"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    o_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"].strip() != "real":
            continue                                   # synthetic: không có người thật, không cần phiếu
        f, pid, cid = r["file"], r["person_id"].strip(), r["consent_id"].strip()
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2", f"clip thật của {pid} không có consent_id")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"].strip() != pid:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid} thuộc {p['person_id']}, clip là {pid}")
            continue
        loi = []
        thieu = [k for k in o_tick if p.get(k, "").strip() != "1"]
        if thieu:
            loi.append("thiếu tick " + ",".join(thieu))
        if p["nguoi_tick"].strip() != "nguoi_tham_gia":
            loi.append(f"nguoi_tick={p['nguoi_tick']} (không tự nguyện)")
        if p["trang_thai"].strip() == "da_rut":
            loi.append(f"đã rút ngày {p['ngay_rut']}")
        if loi:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"{cid}: " + "; ".join(loi))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    # a) chia tập
    tap_cua_nguoi = defaultdict(lambda: defaultdict(list))   # person_id -> split -> [file]
    for r in L["manifest"]:
        f, split = r["file"], L["chia_tap"].get(r["file"], "").strip()
        if r["source"].strip() != "real":
            if split == "test":
                flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3", "dữ liệu synthetic nằm trong tập test")
            continue
        if split:
            tap_cua_nguoi[r["person_id"].strip()][split].append(f)
    for pid, tap in sorted(tap_cua_nguoi.items()):
        if "train" in tap and "test" in tap:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid}: {len(tap['train'])} clip train, {len(tap['test'])} clip test ({';'.join(tap['test'])})")
    # b) ma trận phủ: clip thật theo (phụ kiện, light)
    mt = L["muc_tieu"]
    dem = Counter()
    for r in L["manifest"]:
        if r["source"].strip() != "real":
            continue
        pk = L["nguoi"].get(r["person_id"].strip(), {}).get("phu_kien", "").strip()
        dem[(pk, r["light"].strip())] += 1
    for pk in mt["hang"]:
        for light in mt["cot"]:
            n = dem[(pk, light)]
            if n < mt["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {light}: {n} clip thật < mục tiêu {mt['muc_tieu_moi_o']}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    # sự kiện <-> (cột frame, giá trị); tỉ lệ tối thiểu frame khớp trong sự kiện (eyes_closed: không được có open)
    COT = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip, frs in L["frames"].items():
        so_frame = [int(r["frame"]) for r in frs]
        nhan = {int(r["frame"]): r for r in frs}
        evs = L["events"].get(clip, [])

        # a) sự kiện -> frame (bỏ sự kiện end < start hoặc quá ngắn: checker cơ bản đã cờ, việc cần làm là sửa/xoá sự kiện)
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s or ten not in COT or t - s + 1 < SO_FRAME_TOI_THIEU[ten]:
                continue
            cot, gt = COT[ten]
            trong = [nhan[f] for f in range(s, t + 1) if f in nhan]
            if not trong:
                continue
            if ten == "eyes_closed":
                mo = [int(r["frame"]) for r in trong if r["eye"] == "open"]
                if mo:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed có {len(mo)} frame eye=open ({mo[0]}-{mo[-1]})")
            else:
                khop = sum(r[cot] == gt for r in trong)
                if khop * 2 < len(trong):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: {ten} chỉ {khop}/{len(trong)} frame {cot}={gt}")

        # b) frame -> sự kiện: đoạn đủ dài mà không có sự kiện cùng loại phủ >= một nửa
        #    (sự kiện gõ đảo start/end vẫn tính là có, theo khoảng min-max, để không cờ trùng)
        for ten, (cot, gt) in COT.items():
            khoang = [(min(int(e["start"]), int(e["end"])), max(int(e["start"]), int(e["end"])))
                      for e in evs if e["event"] == ten]
            for i, j in runs([r[cot] == gt for r in frs]):
                a, b = so_frame[i], so_frame[j]
                dai = b - a + 1
                if dai < SO_FRAME_TOI_THIEU[ten]:
                    continue
                phu = max((min(b, t) - max(a, s) + 1 for s, t in khoang), default=0)
                if phu * 2 < dai:
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gt} liên tục {dai} frame nhưng không có sự kiện {ten} phủ (phủ {max(phu, 0)})")

        # c) nhãn frame ngoài tập giá trị (kể cả ô trống)
        for cot, hop_le in GIA_TRI.items():
            sai = defaultdict(list)
            for r in frs:
                if r[cot] not in hop_le:
                    sai[r[cot]].append(int(r["frame"]))
            for gt, ds in sai.items():
                for a, b in gop_frame(ds):
                    flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "tb", "DMS",
                         f"{cot}='{gt}' không thuộc {hop_le}")

        # d) hai sự kiện cùng loại chồng nhau
        for ten in COT:
            ds = sorted((min(int(e["start"]), int(e["end"])), max(int(e["start"]), int(e["end"])), e["row"])
                        for e in evs if e["event"] == ten)
            for k in range(len(ds)):
                for m in range(k + 1, len(ds)):
                    s1, t1, r1 = ds[k]; s2, t2, r2 = ds[m]
                    if s2 <= t1:
                        flag("dms", clip, f"{s2}-{min(t1, t2)}", "chong_lan", "cao", "DMS",
                             f"dòng {r1} ({s1}-{t1}) và dòng {r2} ({s2}-{t2}): hai sự kiện {ten} chồng nhau")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    TI_LE, DAI_MIN = 0.45, 5
    for clip, frs in L["frames"].items():
        so_frame = [int(r["frame"]) for r in frs]
        ear = {m: [] for m in EAR_DIEM}                       # mắt -> EAR từng frame (None nếu thiếu điểm)
        for f in so_frame:
            diem = diem_dung_duoc(L, clip, f)
            for m in EAR_DIEM:
                ear[m].append(ear_mat(diem, m))
        mo = [r["eye"] == "open" for r in frs]
        thap = [False] * len(frs)                             # frame eye=open mà ít nhất một mắt EAR thấp
        muc_mo, mat_thap = {}, defaultdict(set)
        for m, ds in ear.items():
            gt_mo = [v for v, o in zip(ds, mo) if o and v is not None]
            if not gt_mo:
                continue
            muc_mo[m] = statistics.median(gt_mo)            # mức "mắt mở" riêng của clip, riêng từng mắt
            for i, v in enumerate(ds):
                if mo[i] and v is not None and v < TI_LE * muc_mo[m]:
                    thap[i] = True; mat_thap[i].add(m)
        for i, j in runs(thap):
            if j - i + 1 < DAI_MIN:
                continue
            mats = sorted(set().union(*(mat_thap[k] for k in range(i, j + 1))))
            nho = {m: min(ear[m][k] for k in range(i, j + 1) if ear[m][k] is not None) for m in mats}
            flag("dms", clip, f"{so_frame[i]}-{so_frame[j]}", "ear_vs_nhan", "tb", "DMS × Bài 3",
                 f"eye=open {j - i + 1} frame mà EAR thấp: " +
                 "; ".join(f"{m} min {nho[m]:.3f} < 45% mức mở {muc_mo[m]:.3f}" for m in mats))

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    CAP_LR = (("mattrai", "matphai"), ("longmaytrai", "longmayphai"))
    for clip, frs in L["frames"].items():
        loi = defaultdict(list)                       # (quy_tac, chi_tiet) -> [frame]
        for f in (int(r["frame"]) for r in frs):
            dong = L["diem"].get((clip, f), [])
            if not dong:
                continue                              # frame không có điểm nào: không phải lỗi cấu trúc skeleton
            # Point ID lặp trong group
            dem = Counter((p["group"], int(p["point_id"])) for p in dong)
            for (g, pid), n in sorted(dem.items()):
                if n > 1:
                    loi[("trung_point_id", f"group {g}: Point ID {pid} lặp {n} lần")].append(f)
            # skeleton thiếu hẳn
            co = {p["skeleton"] for p in dong}
            for sk in SKELETON:
                if sk not in co:
                    loi[("thieu_skeleton", f"không có điểm nào của skeleton {sk}")].append(f)
            # vừa Occluded vừa Outside
            for p in dong:
                if p["occluded"] == "1" and p["outside"] == "1":
                    loi[("occ_va_out", f"điểm {p['point_id']} vừa occluded=1 vừa outside=1")].append(f)
            # trái/phải theo ảnh: x trung bình skeleton trái < skeleton phải
            xs = defaultdict(list)
            for p in dong:
                if p["x"] != "" and p["outside"] == "0":
                    xs[p["skeleton"]].append(float(p["x"]))
            dao = [f"{trai}/{phai}" for trai, phai in CAP_LR
                   if xs[trai] and xs[phai] and statistics.mean(xs[trai]) >= statistics.mean(xs[phai])]
            if dao:                                   # một cờ cho mỗi đoạn, ghi rõ cặp nào đảo
                loi[("dao_trai_phai", "x TB bên trái >= bên phải ảnh: " + ", ".join(dao))].append(f)
        for (qt, ct), ds in loi.items():
            for a, b in gop_frame(ds):
                flag("dms", clip, f"{a}-{b}", qt, "cao", "Bài 3", ct)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    kich_thuoc = {im["id"]: (int(im["width"]), int(im["height"]))
                  for im in L["coco"]["images"]}

    for img, anns in L["anh"].items():
        width, height = kich_thuoc[img]
        mat_na = []
        day_cheo = defaultdict(list)

        for a in anns:
            if L["ten_lop"][a["category_id"]] != "seatbelt":
                continue
            # Gộp tất cả polygon của một annotation thành một mặt nạ pixel.
            im = Image.new("1", (width, height), 0)
            draw = ImageDraw.Draw(im)
            for poly in a.get("segmentation", []):
                if len(poly) >= 6 and len(poly) % 2 == 0:
                    draw.polygon(list(zip(poly[::2], poly[1::2])), fill=1)
            mask = np.asarray(im, dtype=bool)
            area = int(np.count_nonzero(mask))
            if area == 0:
                continue
            mat_na.append((a, mask, area))
            at = a.get("attributes", {})
            if at.get("part") == "diagonal" and at.get("seat"):
                day_cheo[at["seat"]].append((a, mask))

        for person in anns:
            if L["ten_lop"][person["category_id"]] != "person":
                continue
            at = person.get("attributes", {})
            seat = at.get("seat")
            if not seat:  # Thiếu seat được checker Bài 1 báo riêng.
                continue
            diagonals = day_cheo.get(seat, [])
            if at.get("belt") == "fastened" and not diagonals:
                flag("oms", img, f"ann={person['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"{seat}: belt=fastened nhưng không có mặt nạ diagonal cùng ghế")

            pts = L["pose"].get(person["id"], {})
            for belt, mask in diagonals:
                phu_tay = []
                for k in (10, 11):
                    p = pts.get(k)
                    if (p is None or p.get("occluded") != "0" or p.get("outside") != "0"
                            or p.get("x", "") == "" or p.get("y", "") == ""):
                        continue
                    x, y = float(p["x"]), float(p["y"])
                    if 0 <= x < width and 0 <= y < height and mask[int(y), int(x)]:
                        phu_tay.append(f"{k}=({x:g},{y:g})")
                if phu_tay:
                    flag("oms", img, f"ann={belt['id']};{person['id']}",
                         "mat_na_phu_tay", "cao", "Bài 2",
                         f"{seat}: mặt nạ diagonal #{belt['id']} phủ cổ tay Visible "
                         + ", ".join(phu_tay))

        # Mỗi cặp chỉ so một lần; dùng diện tích mask, không dùng bbox hay IoU.
        for i, (a, mask_a, area_a) in enumerate(mat_na):
            for b, mask_b, area_b in mat_na[i + 1:]:
                giao = int(np.count_nonzero(mask_a & mask_b))
                nho = min(area_a, area_b)
                if giao * 10 > nho * 3:
                    flag("oms", img, f"ann={a['id']};{b['id']}",
                         "mat_na_trung", "cao", "Bài 2",
                         f"Mặt nạ #{a['id']} và #{b['id']}: giao {giao}/{nho} pixel "
                         f"= {100 * giao / nho:.1f}% diện tích mặt nạ nhỏ hơn (>30%)")

def todo7_bai4_pose(L):
    """Kiểm pose: thiếu skeleton, trạng thái, scope và trái/phải."""

    # Có tọa độ và không nằm ngoài ảnh.
    def co_toa_do(p):
        return (
            p is not None
            and p.get("x", "") != ""
            and p.get("y", "") != ""
            and p.get("outside") == "0"
        )

    # Visible: có tọa độ, không Outside và không Occluded.
    def visible(p):
        return co_toa_do(p) and p.get("occluded") == "0"

    # Duyệt từng ảnh, rồi từng annotation trong ảnh.
    for img, anns in L["anh"].items():
        for person in anns:
            if L["ten_lop"][person["category_id"]] != "person":
                continue

            ann_id = person["id"]
            vi_tri = f"ann={ann_id}"
            pts = L["pose"].get(ann_id, {})

            # 1. Người không có skeleton pose.
            if not pts:
                flag(
                    "oms", img, vi_tri,
                    "thieu_pose", "cao", "Bài 4",
                    "person không có skeleton pose"
                )
                continue

            # 2. Điểm vừa Occluded vừa Outside.
            loi_trang_thai = [
                str(k) for k, p in pts.items()
                if p.get("occluded") == "1"
                and p.get("outside") == "1"
            ]

            if loi_trang_thai:
                flag(
                    "oms", img, vi_tri,
                    "pose_occ_out", "cao", "Bài 4",
                    "Điểm vừa Occluded vừa Outside: "
                    + ",".join(loi_trang_thai)
                )

            # 3. Ít điểm Visible nhưng thiếu UNCERTAIN_SCOPE.
            so_visible = sum(visible(p) for p in pts.values())

            con_moc_dau = any(
                co_toa_do(pts.get(k)) for k in MOC_DAU
            )

            co_scope = any(
                p.get("scope", "").strip() == "UNCERTAIN_SCOPE"
                for p in pts.values()
            )

            if (
                con_moc_dau
                and so_visible < NGUONG_POSE_VISIBLE
                and not co_scope
            ):
                flag(
                    "oms", img, vi_tri,
                    "pose_thieu_scope", "cao", "Bài 4",
                    f"Chỉ {so_visible} điểm Visible, "
                    "còn mốc đầu nhưng thiếu UNCERTAIN_SCOPE"
                )

            # 4. Kiểm trái/phải ở vai và hông.
            cap_dao = []

            for r, l, ten_cap in (
                (6, 7, "vai"),
                (12, 13, "hông"),
            ):
                pr = pts.get(r)
                pl = pts.get(l)

                if co_toa_do(pr) and co_toa_do(pl):
                    if float(pl["x"]) >= float(pr["x"]):
                        cap_dao.append(
                            f"{ten_cap}: x({l}) >= x({r})"
                        )

            if cap_dao:
                flag(
                    "oms", img, vi_tri,
                    "pose_dao_lr", "cao", "Bài 4",
                    "; ".join(cap_dao)
                )

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    # Ngưỡng MAR chọn từ dữ liệu lô luyện: frame yawn có MAR >= 0,6; nói/ngậm <= 0,3 -> lấy 0,5 ở giữa.
    MAR_CAO, MAR_THAP, DAI_MIN = 0.5, 0.3, 10
    for clip, frs in L["frames"].items():
        so_frame = [int(r["frame"]) for r in frs]
        ms = [mar(diem_dung_duoc(L, clip, f)) for f in so_frame]   # None khi môi Outside (khẩu trang) -> bỏ qua
        # ngáp bỏ sót: MAR cao mà mouth không phải yawn (bỏ occluded)
        cao = [m is not None and m > MAR_CAO and r["mouth"] not in ("yawn", "occluded") for m, r in zip(ms, frs)]
        # nói/ngậm bị ghi yawn: mouth=yawn mà MAR thấp
        thap = [m is not None and m < MAR_THAP and r["mouth"] == "yawn" for m, r in zip(ms, frs)]
        for ds, mo_ta in ((cao, f"MAR > {MAR_CAO} mà mouth không phải yawn"), (thap, f"mouth=yawn mà MAR < {MAR_THAP}")):
            for i, j in runs(ds):
                if j - i + 1 >= DAI_MIN:
                    nhan = Counter(frs[k]["mouth"] for k in range(i, j + 1))
                    flag("dms", clip, f"{so_frame[i]}-{so_frame[j]}", "mar_vs_nhan", "tb", "DMS × Bài 3",
                         f"{mo_ta}: {j - i + 1} frame, nhãn {dict(nhan)}")

    # Số lần xảy ra so với kịch bản, đếm theo đoạn nhãn frame đủ dài (hành vi thật trong clip).
    # Sự kiện thiếu / đặt lệch / chồng / quá ngắn đã có cờ TODO-3 và checker cơ bản, nên không cờ lặp ở đây;
    # chỉ cờ khi chính hành vi trong clip lệch kịch bản (vd kịch bản ngáp 2 lần mà clip chỉ ngáp 1).
    COT = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    def so_lan(clip, ten):
        frs = L["frames"][clip]; so_frame = [int(r["frame"]) for r in frs]
        cot, gt = COT[ten]
        return sum(so_frame[j] - so_frame[i] + 1 >= SO_FRAME_TOI_THIEU[ten]
                   for i, j in runs([r[cot] == gt for r in frs]))
    kb_clip = {r["file"].rsplit(".", 1)[0]: r["scenario"] for r in L["manifest"]}
    for clip in L["frames"]:
        kb = L["kich_ban"].get(kb_clip.get(clip, ""))
        if not kb:
            continue
        ky_vong = Counter()
        for phan in kb["su_kien_ky_vong"].split(";"):
            if "=" in phan:
                ten, n = phan.split("="); ky_vong[ten.strip()] = int(n)
        thuc = {t: so_lan(clip, t) for t in COT}
        lech = {t: (ky_vong[t], thuc[t]) for t in COT if ky_vong[t] != thuc[t]}
        if lech:
            flag("dms", clip, "", "lech_kich_ban", "thap", "DMS",
                 f"{kb['scenario']}: " + "; ".join(f"{t} kỳ vọng {a}, nhãn frame có {b} đoạn" for t, (a, b) in sorted(lech.items())))

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
