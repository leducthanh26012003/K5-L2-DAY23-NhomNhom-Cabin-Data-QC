# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập ban đầu: Lê Đức Thanh · Phụ trách tổng hợp QA: Phạm Trần Anh (2A202604057)
Ngày: 09/12/2026 · Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Bản tổng hợp có kết quả đối chiếu tại `ket-qua/kiem_tra_qa.md`; Phạm Trần Anh đã xác nhận cá nhân kết quả kiểm chéo hồ sơ/OMS ngày 09/12/2026. Lê Đức Thanh đã kiểm chéo và chốt báo cáo của Phạm Trần Anh theo xác nhận ngày 09/12/2026.

Script: `src/kiem_cabin.py` (TODO-1 → TODO-7 + `mar_vs_nhan`), lệnh `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`.
Trên lô luyện CAB-L01: precision bắt buộc 89,7 %, recall bắt buộc 100 % (26/26).

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest (300 real, 54 synthetic), 56 phiếu, 110 người, 354 dòng chia tập, 15 ô ma trận | 27 | 24 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2 880 frame, 11 sự kiện, 143 695 điểm Bài 3 | 16 | 12 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn (97 person, 10 child_seat, 7 item, 150 seatbelt), 1 632 điểm pose | 12 | 12 |
| **Tổng** | | **55** | **48** |

## 2. Người xem gì
- Đã mở ảnh/video/bảng: **55/55 cờ** (cách chọn: mở toàn bộ, gồm tất cả 12 cờ OMS mức cao; DMS mở frame trong đoạn bằng `xem.py dms/ear`,
  OMS mở ảnh bằng `xem.py oms`, hồ sơ đối chiếu dòng bảng). Kết quả ghi ở `ket-qua/issue_list.csv` I-001 → I-058, ảnh ở `ket-qua/issue/`.
- Trong số đã mở: **54 lỗi thật, 1 hợp lệ** (I-001 `cab_2019`: "GPS tắt khi thu", không có toạ độ) -> tỷ lệ cờ dẫn tới vấn đề sau đối chiếu = 54/55 ≈ **98,2 %**.
  Đây là tỷ lệ theo kết luận issue, không phải precision theo đúng mã lỗi của grader; các cờ cùng lỗi gốc chưa được khử trùng ở tỷ lệ này.
  Ba cờ `thieu_mat_na` đều là lỗi thật nhưng chỉ một ca đúng là thiếu mặt nạ (I-051); hai ca còn lại là belt thiếu căn cứ (I-054) và seat gán theo đầu (I-055).
- Mẫu kiểm tay ngoài cờ: đọc toàn bộ 354 dòng `file` và `ghi_chu` của manifest, thấy **3 lỗi** script không cờ
  (I-028 tên `tran.thi.binh_dms03.mp4`, I-029 toạ độ không kèm chữ GPS, I-030 biển số `30A-512.34`) -> lỗi danh tính lọt ≈ 3/5 ca thật.
- Mẫu OMS ngoài cờ bổ sung: **5 ảnh** image_id **1, 2, 4, 5, 6**, chọn theo thứ tự tăng dần trong các ảnh không có cờ OMS. Đã đối chiếu ảnh có nhãn, thuộc tính COCO và pose trong phạm vi seat, age/belt, dây nhìn thấy, sự hiện diện và thứ tự vai/hông. **Chưa phát hiện lỗi bổ sung trong phạm vi kiểm**. Chi tiết: `ket-qua/mau_ngoai_co.csv`, ảnh `ket-qua/issue/qa_oms_*.png`. Mẫu nhỏ, có chủ đích; không suy ra toàn lô có tỷ lệ lỗi 0%.
- DMS chưa bổ sung mẫu đoạn ngoài cờ, nên chưa ước lượng được tỷ lệ lọt phần này.

Phân bố lỗi thật:

| Phần | Phạm vi | Lỗi đã xác nhận |
|---|---|---|
| Hồ sơ | 17 clip thật không dùng được vì phiếu (2 thiếu, 1 sai người, 14 phiếu không hợp lệ), 5 dòng lộ danh tính, 3 ảnh synthetic ở test, P002 ở cả train/test, 3 ô ma trận thiếu | I-002 → I-030 |
| DMS | **8/8 clip** có lỗi: sự kiện lệch/thiếu/chồng (cab_1001, 1003, 1007), nhãn eye sai (cab_1004), end<start (cab_1002), chớp mắt gán thành sự kiện (cab_1005), gaze trống, ngáp ghi sai nhãn (cab_1008), 4 lỗi điểm Bài 3 | I-031 → I-046 |
| OMS | **12/40 ảnh** có lỗi: thuộc tính person (seat, age, belt), mặt nạ dây (thiếu, trùng, phủ tay), pose (đảo L/R, Occ+Out, thiếu scope, thiếu skeleton) | I-047 → I-058 |

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được:**
  - Danh tính không theo mẫu `Ho_Ten` hoặc chữ GPS (tên viết thường, toạ độ trần, biển số) — đã thấy 3 ca khi đọc tay (I-028 → I-030).
  - OMS: seat gán theo đầu thay vì hông, belt=fastened khi ngực bị che, trẻ trong ghế trẻ em thiếu nhãn person, box lỏng hoặc thiếu hẳn person. Script chỉ bắt
    gián tiếp khi lỗi kéo theo cờ khác (I-054, I-055 lộ ra qua `thieu_mat_na`); trên lô luyện các loại này đều lọt.
  - Bài 3: điểm nằm ngoài hộp mặt và skeleton nhảy vị trí giữa hai frame chưa có quy tắc.
  - Nhãn sai nhưng nhất quán với điểm (EAR và eye cùng sai) không bị `ear_vs_nhan` bắt.
- **Quy tắc còn báo nhầm:**
  - `danh_tinh` cờ mọi ghi chú có chữ "GPS" (I-001). Sửa: chỉ cờ khi có cặp số dạng toạ độ, bỏ qua "GPS tắt".
  - `thieu_mat_na` đúng đối tượng nhưng sai nguyên nhân 2/3 ca trên CAB-B01 và 2/3 ca trên lô luyện. Sửa: kiểm vai Visible và seat theo hông trước,
    chỉ báo `thieu_mat_na` khi hai điều kiện đó đã đúng.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: **Rework** — không gửi khách lô CAB-B01.
- Lý do (dẫn mã issue):
  - Lỗi nhãn có tính hệ thống: 8/8 clip DMS (I-031 → I-046) và 12/40 ảnh OMS (I-047 → I-058) có lỗi thật, cần sửa các issue đã xác nhận và mở rộng kiểm tra những lỗi tương tự trong lô. Chưa có ngưỡng định lượng do nhóm công bố để quyết định phải gán lại toàn bộ.
  - Hồ sơ pháp lý chưa sạch: P021 đã rút đồng ý nhưng 5 clip còn trong lô (I-007 → I-011); 9 clip khác có phiếu thiếu tick hoặc không tự nguyện (I-012 → I-020),
    2 clip không có phiếu (I-004, I-005), 1 phiếu sai người (I-006); 5 dòng lộ danh tính (I-002, I-003, I-028 → I-030).
  - Chia tập làm sai lệch đánh giá: synthetic ở test (I-021 → I-023), P002 rò rỉ train/test (I-024); ma trận thiếu 3 ô `khau_trang` (I-025 → I-027).
- Việc phải xong trước khi gửi khách:
  1. Xoá 5 clip của P021 cùng nhãn, ghi log và báo team model; tạm giữ 9 clip của C026/C045 và 2 clip thiếu phiếu tới khi có phiếu hợp lệ; sửa `cab_2094` về C002.
  2. Đổi tên file, xoá toạ độ và biển số ở 5 dòng danh tính.
  3. Chuyển `syn_0001`–`0003` về train; đưa toàn bộ clip của P002 về một tập; lên kế hoạch thu thêm clip thật cho 3 ô `khau_trang` (`dem_ir`, `nang_gat`, `ham`).
  4. Chỉnh nhãn trong 8 clip DMS và 12 ảnh OMS theo `viec_can_lam` trong issue list; mở rộng mẫu OMS ngoài cờ sang seat theo hông, belt và trẻ trong ghế trẻ em; bổ sung mẫu đoạn DMS ngoài cờ.
  5. Chạy lại `kiem_cabin.py` trên lô đã sửa, mở lại toàn bộ cờ mức cao, rồi quyết định lại.

Các việc trên là đề xuất xử lý sau QC. Dữ liệu đầu vào trong bài nộp được giữ nguyên để chạy lại trên bộ chuẩn.
