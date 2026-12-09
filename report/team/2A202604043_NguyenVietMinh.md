# Báo cáo cá nhân · Day 23

- MSSV: 2A202604043
- Họ và tên: Nguyễn Viết Minh
- Tên nhóm: NhomNhom

## Phần việc và bằng chứng

Phụ trách phần DMS của `src/kiem_cabin.py` (TODO-3, TODO-4, tuỳ chọn MAR/kịch bản) và xác nhận cờ DMS.

**1. TODO-3 · sự kiện ↔ nhãn frame**, hàm `todo3_dms_su_kien_vs_frame` (commit `02f6669`).

| Kiểm tra | Điều kiện | Mã quy tắc |
|---|---|---|
| Sự kiện → frame | `eyes_closed` có frame `eye=open`; `yawn`/`phone` có dưới một nửa frame `mouth=yawn`/`gaze=phone`. Bỏ qua sự kiện gõ đảo hoặc quá ngắn (checker cơ bản đã cờ, việc cần làm là sửa/xoá) | `su_kien_vs_frame` |
| Frame → sự kiện | Đoạn `eye=closed` ≥16, `mouth=yawn` ≥30, `gaze=phone` ≥30 frame mà không có sự kiện cùng loại phủ ≥ một nửa (sự kiện gõ đảo vẫn tính là có) | `frame_thieu_su_kien` |
| Giá trị nhãn | Nhãn frame ngoài `GIA_TRI`, kể cả ô trống | `gia_tri_khong_hop_le` |
| Chồng lấn | Hai sự kiện cùng loại trong một clip chồng nhau | `chong_lan` |

**2. TODO-4 · EAR theo từng clip**, hàm `todo4_dms_ear` (commit `765f9b9`).
EAR từng mắt bằng `ear_mat`; mức "mắt mở" = trung vị EAR ở các frame `eye=open` của chính clip, tính riêng từng mắt;
cờ `ear_vs_nhan` khi có đoạn ≥5 frame `eye=open` mà EAR < 45% mức mở.

**3. Tuỳ chọn · MAR và kịch bản**, hàm `tuychon_dms_mar_kich_ban` (commit `2edc408`).
- `mar_vs_nhan`: MAR môi trong > 0,5 liên tục ≥10 frame mà `mouth` không phải yawn/occluded, hoặc `mouth=yawn` mà MAR < 0,3.
  Ngưỡng chọn từ phân bố MAR lô luyện: frame yawn có MAR từ 0,61 trở lên, frame closed/talk thường ≤ 0,3. Môi Outside (khẩu trang) thì `mar()` trả None và được bỏ qua.
- `lech_kich_ban`: số đoạn nhãn frame đủ dài của mỗi loại sự kiện khác `su_kien_ky_vong` trong `kich_ban.csv` → cờ cấp clip.
  Đếm theo đoạn nhãn frame chứ không theo dòng `events.csv`: bản đếm theo sự kiện cờ lặp lại các lỗi TODO-3 đã bắt (cab_9002, cab_9001 trên lô luyện).
- Thử trên dữ liệu giả: 5 clip sai cố ý → cả 5 có cờ; 5 clip đúng → 0 cờ.

**Kết quả trên lô luyện** (`cham_report`):

| Phiên bản | Số cờ | Precision bắt buộc | Recall bắt buộc |
|---|---|---|---|
| Bản gốc | 30 | 26,7% | 30,8% (8/26) |
| + TODO-3 (chưa có TODO-1/2) | 34 | 33,3% | 42,3% (11/26) |
| + TODO-1/2 của Thanh | 29 | 95,0% | 73,1% (19/26) |
| + TODO-4 | 30 | 95,0% | 73,1% (thêm 1 cờ trùng, không có cờ nhầm) |
| + tuỳ chọn MAR/kịch bản | 30 | 95,0% | 73,1% (tuỳ chọn không có cờ nhầm) |

DMS bắt buộc của TODO-3/4 trên lô luyện: `ngap_lech`, `nham_khong_su_kien`, `nhan_mat_sai` đều 1/1; clip đeo kính `cab_9002` không bị cờ EAR.

**Trên lô chấm CAB-B01**: 12 cờ DMS trong `ket-qua/report_CAB-B01.csv`; ảnh để xác nhận trong `ket-qua/issue/xem_cab_*.png`.
Kết quả xác nhận: 12 dòng DMS I-035 đến I-046 trong `ket-qua/issue_list.csv`.

## Điều rút ra

**Cờ cần kiểm tay: I-044 · `cab_1003` 154-171 · `ear_vs_nhan`.**
Script cờ đoạn 18 frame ghi `eye=open` mà EAR thấp. Nếu chỉ đọc cờ thì dễ kết luận "nhãn sai, mắt đang nhắm" rồi sửa nhãn.
Khi tách từng mắt thì chỉ mắt trái ảnh có EAR khoảng 0,035, còn mắt phải vẫn 0,22, đúng bằng mức mở của clip.
Người trong clip đeo kính (kịch bản DMS-03), và khi mở ảnh frame 160 tôi thấy mắt trái mở bình thường như mắt phải.
Vì vậy lỗi nằm ở điểm Bài 3 của mắt trái (lóa kính làm điểm mí bị đặt sai), không phải ở nhãn `eye`.
Việc cần làm là đặt lại điểm `mattrai` 14–21 trong đoạn này và giữ nguyên `eye=open`.
Ca này cho thấy cùng một mã cờ có hai cách sửa ngược nhau. Nếu sửa hàng loạt theo cờ thì sẽ biến một nhãn đúng thành nhãn sai.

Cùng clip này cũng là lý do ngưỡng EAR phải tính theo từng clip. Mức mở của người đeo kính chỉ khoảng 0,21, nên ngưỡng chung 0,2 sẽ cờ nhầm gần như cả clip.
Trên lô luyện, clip đeo kính `cab_9002` không bị cờ sau khi dùng ngưỡng 45% trung vị của chính clip.

**Lỗi có thể bỏ lọt.** TODO-4 chỉ xét frame ghi `open`. Nếu điểm mắt bị lóa mà nhãn lại ghi `closed` hoặc `half`, script không thấy được.
Ngoài ra, quy tắc `lech_kich_ban` đếm theo đoạn nhãn frame: nếu cả nhãn frame lẫn sự kiện cùng thiếu một lần nhắm mắt thì clip vẫn "khớp" với số đếm sai.
Hướng xử lý: thêm quy tắc so EAR hai mắt với nhau (lệch một mắt thì nghi điểm sai, thấp cả hai mắt thì nghi nhãn sai),
và khi kiểm tay thì lấy mẫu thêm vài đoạn không bị cờ ở các clip đeo kính.
