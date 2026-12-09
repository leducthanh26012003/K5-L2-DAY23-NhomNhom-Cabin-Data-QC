# Báo cáo cá nhân · Day 23

- MSSV: 2A202604056
- Họ và tên: Cao Văn Dương
- Tên nhóm: NhomNhom (theo tên fork `K5-L2-DAY23-NhomNhom-Cabin-Data-QC`)

## Phần việc và bằng chứng

**1. TODO-5 · Bài 3, cấu trúc Facial Landmark 50** trong `src/kiem_cabin.py`, hàm `todo5_bai3_cau_truc`.
Xét từng (clip, frame) trong `dms/face_points.csv`, gộp frame liền nhau bằng `gop_frame()` để báo theo đoạn:

| Kiểm tra | Điều kiện | Mã quy tắc |
|---|---|---|
| Trùng ID | Một Point ID xuất hiện hơn một lần trong cùng group | `trung_point_id` |
| Thiếu skeleton | Một skeleton trong `SKELETON` không có dòng nào | `thieu_skeleton` |
| Occluded + Outside | Một điểm vừa `occluded=1` vừa `outside=1` | `occ_va_out` |
| Trái/phải theo ảnh | x TB `mattrai` (14–21) ≥ `matphai` (22–29), hoặc `longmaytrai` (0–4) ≥ `longmayphai` (5–9); chỉ lấy điểm có toạ độ và `outside=0` | `dao_trai_phai` |

**Kết quả trên lô luyện** (`cham_report`): bắt 3/3 lỗi Bài 3 trong đáp án (`dao_trai_phai` cab_9002 160–190,
`trung_point_id` cab_9003 40–49, `occ_va_out` cab_9003 300–310), không có cờ nhầm. Toàn script sau TODO-5:
precision bắt buộc 95,7%, recall 84,6% (22/26); các lỗi còn lọt lúc đó thuộc TODO-6/7 OMS.

**2. Xác nhận cờ Bài 3 trên CAB-B01.** TODO-5 ra 4 cờ, tôi mở từng frame bằng `src/xem.py dms` và ghi
`ket-qua/issue_list.csv` I-031 đến I-034, ảnh bằng chứng trong `ket-qua/issue/`:

| Issue | Cờ | Kết luận | Việc cần làm |
|---|---|---|---|
| I-031 | cab_1002 30–60 `dao_trai_phai` | Lỗi thật: nhãn mắt và lông mày tráo đúng cho nhau, ảnh không lật, head=front | Đổi lại Point ID theo ảnh |
| I-032 | cab_1005 200–209 `trung_point_id` | Lỗi thật: điểm "20" thứ hai nằm đúng chỗ điểm 21 | Đổi ID thành 21, không cần vẽ lại |
| I-033 | cab_1006 20–80 `thieu_skeleton` | Lỗi thật: lông mày phải ảnh bị che (nắng xiên), người gán bỏ cả skeleton | Vẽ đủ 5 điểm với `occluded=1` |
| I-034 | cab_1006 220–230 `occ_va_out` | Lỗi thật: điểm 27 nằm trong hộp mặt và nhìn thấy rõ | Sửa về `occluded=0, outside=0` |

**3. Quy tắc nhờ AI viết** · `ket-qua/prompt_ai.md`, bộ thử `src/thu_todo5.py`.
Prompt 4 phần cho TODO-5. Bộ 5 ca sai cố ý ra đủ 5 cờ, đúng mã; bộ 5 ca đúng (điểm chỉ bị che, điểm outside có x trống,
mặt dịch ngang, mắt nhắm sát nhau…) ra 0 cờ. Chỗ phải sửa trong code AI viết: bản đầu ra 2 cờ `dao_trai_phai`
cho cùng một đoạn (một cho mắt, một cho lông mày), đã gộp thành một cờ ghi rõ cặp nào đảo.

**4. Kiểm chéo TODO-3 và TODO-4 của Nguyễn Viết Minh.**
- Chạy lại trên lô luyện: phần DMS bắt đủ `ngap_lech`, `nham_khong_su_kien`, `nhan_mat_sai`, không có cờ nhầm.
  Ca hợp lệ người đeo kính cab_9002 không bị cờ nhờ ngưỡng EAR theo từng clip. 8 test trong `tests/test_qc.py` qua.
- Soát code: ngưỡng (nhắm ≥16 frame, ngáp/điện thoại ≥30, phủ ≥ một nửa, EAR < 45% trung vị lúc mở, đoạn ≥5 frame)
  và mã quy tắc khớp yêu cầu và `docs/ma-quy-tac.md`.
- Soát issue của Minh trên CAB-B01: đồng ý với I-040/I-045 (cab_1004, nhãn eye sai, sự kiện đúng),
  I-042/I-043 (cab_1007, sự kiện dòng 10 lặp dòng 9) và I-044 (cab_1003, lóa kính làm lệch điểm mattrai, không phải nhắm mắt).
- Góp ý cho Minh: các hàm coi frame trong `frames.csv` là liên tục; cờ `su_kien_vs_frame` của cab_1007 dòng 10
  là hệ quả của lỗi `chong_lan` nên có thể bị tính là cờ nhầm.

## Điều rút ra

**Cờ cần kiểm tay: `thieu_skeleton` ở cab_1006 (I-033).** Dữ liệu chỉ cho biết 5 điểm lông mày phải không có dòng nào,
không cho biết vì sao. Có ba khả năng dẫn tới ba cách sửa khác nhau: lông mày nhìn thấy (người gán bỏ sót, vẽ thường),
bị che (vẽ với `occluded=1`) hoặc ra ngoài khung (`outside=1`). Tôi mở frame 20, 50, 80 và thấy lông mày bị che trong cảnh
nắng xiên, nên việc cần làm là vẽ đủ điểm với Occluded. Script chỉ biết là thiếu, còn sửa thế nào phải xem ảnh mới quyết.

**Lỗi có thể bỏ lọt:**
- Quy tắc trái/phải so x **trung bình** của cả skeleton. Nếu chỉ vài điểm bị tráo (ví dụ khoé 14 đổi với 22),
  trung bình có thể chưa đảo và script không cờ.
- `thieu_skeleton` chỉ bắt skeleton thiếu **hẳn**. Skeleton thiếu một phần (ví dụ mắt còn 4/8 điểm) không bị cờ.

Cách xử lý: nhóm ghi hai điểm này vào phần rủi ro đã biết của Ô 4. Nếu còn thời gian, tôi sẽ thêm kiểm tra số điểm
mỗi skeleton bằng đúng độ dài trong `SKELETON`, và làm phần tuỳ chọn vị trí Bài 3 (`diem_ngoai_hop`, `nhay_diem`)
để bắt điểm đặt sai chỗ mà cấu trúc vẫn đúng.
