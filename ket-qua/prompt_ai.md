# Quy tắc nhờ trợ lý AI viết: TODO-5 · Bài 3 cấu trúc Facial Landmark 50

Người làm: Cao Văn Dương · Trợ lý AI: Claude Code · Hàm: `todo5_bai3_cau_truc` trong `src/kiem_cabin.py`
Bộ thử: `src/thu_todo5.py` (chạy `python src/thu_todo5.py`)

## Prompt đã dùng (4 phần)

> **1. Dữ liệu vào.** `dms/face_points.csv`, cột `clip, frame, group, skeleton, point_id, x, y, occluded, outside`.
> Mỗi frame một mặt (group `F1`), 50 điểm, Point ID 0–49. `x` trống khi điểm ngoài ảnh. `occluded`, `outside` là `0`/`1`.
> Trong script, dữ liệu đã nạp sẵn: `L["diem"][(clip, frame)]` là list dòng của frame đó, `L["frames"][clip]` là list frame của clip.
> Bảng skeleton lấy từ `SKELETON` trong `src/cabin_chuan.py`.
>
> **2. Quy tắc** (chép từ guideline Bài 3, Day 21 và bảng mã `docs/ma-quy-tac.md`). Với mỗi (clip, frame):
> - một Point ID xuất hiện hơn một lần trong cùng group → `trung_point_id`;
> - một skeleton trong `SKELETON` không có dòng nào → `thieu_skeleton`;
> - một điểm vừa `occluded=1` vừa `outside=1` → `occ_va_out`;
> - trái/phải **theo ảnh**: x trung bình của `mattrai` (14–21) phải nhỏ hơn `matphai` (22–29), x trung bình của `longmaytrai` (0–4) phải nhỏ hơn `longmayphai` (5–9); sai → `dao_trai_phai`.
>   Chỉ lấy điểm có toạ độ và `outside=0`.
>
> **3. Kết quả ra.** Gọi `flag("dms", clip, "a-b", <mã>, "cao", "Bài 3", <chi tiết>)` cho mỗi đoạn frame liền nhau
> (gộp bằng `gop_frame()`, a-b tính cả hai đầu). Dòng được ghi vào `ket-qua/report_CAB-B01.csv`
> với cột `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`.
>
> **4. Ràng buộc.** Chỉ dùng thư viện chuẩn và hàm đã có trong script (`Counter`, `defaultdict`, `statistics`, `gop_frame`).
> Không đọc ảnh hay video. Mỗi quy tắc ngắn gọn, dưới 15 dòng. Không tự đặt ngưỡng hay quy tắc ngoài danh sách trên.

Không dán ảnh mặt hay video vào trợ lý AI. Trợ lý chỉ thấy tên cột và vài dòng toạ độ mẫu.

## Thử trước khi tin

Bộ thử dựng một frame mặt chuẩn bằng toạ độ giả (mỗi skeleton đặt quanh một tâm x, bên trái ảnh nhỏ hơn bên phải),
rồi làm sai đúng một chỗ ở mỗi ca.

### 5 ca SAI cố ý (phải ra đủ 5 cờ)

| Ca | Cách làm sai | Mong đợi | Kết quả |
| --- | --- | --- | --- |
| S1 | Tráo toạ độ x giữa `mattrai` và `matphai` | `dao_trai_phai` | 1 cờ `dao_trai_phai` ✅ |
| S2 | Tráo toạ độ x giữa `longmaytrai` và `longmayphai` | `dao_trai_phai` | 1 cờ `dao_trai_phai` ✅ |
| S3 | Đổi Point ID 21 thành 20 (20 lặp, thiếu 21) | `trung_point_id` | 1 cờ `trung_point_id` ✅ |
| S4 | Điểm 33 đặt `occluded=1` và `outside=1` | `occ_va_out` | 1 cờ `occ_va_out` ✅ |
| S5 | Xoá toàn bộ 8 dòng của `matphai` | `thieu_skeleton` | 1 cờ `thieu_skeleton` ✅ |

**Bộ SAI: 5 cờ / 5 ca, đúng mã cả 5.**

### 5 ca ĐÚNG (phải ra 0 cờ)

| Ca | Tình huống hợp lệ | Vì sao dễ cờ nhầm | Kết quả |
| --- | --- | --- | --- |
| D1 | Mặt chuẩn đủ 50 điểm | Ca gốc | 0 cờ ✅ |
| D2 | Điểm 27 chỉ `occluded=1` (bị che) | Bị che vẫn là hợp lệ, chỉ cờ khi kèm `outside=1` | 0 cờ ✅ |
| D3 | Điểm 5 `outside=1`, `x`, `y` trống | Code ép `float("")` sẽ lỗi; điểm outside không được tính vào x trung bình | 0 cờ ✅ |
| D4 | Cả mặt dịch sang phải 200 px | Quy tắc so trái với phải, không so với vị trí tuyệt đối | 0 cờ ✅ |
| D5 | Mắt nhắm, khoé trong hai mắt kéo sát vào nhau | Hai mắt gần nhau nhưng x trung bình vẫn đúng thứ tự | 0 cờ ✅ |

**Bộ ĐÚNG: 0 cờ / 5 ca.**

### Thử trên lô luyện CAB-L01 (có đáp án)

| Lỗi trong đáp án | Script |
| --- | --- |
| `dao_trai_phai` cab_9002, frame 160–190 | trúng ✅ |
| `trung_point_id` cab_9003, frame 40–49 | trúng ✅ |
| `occ_va_out` cab_9003, frame 300–310 | trúng ✅ |

Bài 3: 3/3 lỗi, 0 cờ nhầm. Toàn script sau khi thêm TODO-5: precision 95,7%, recall 84,6% phần bắt buộc
(các lỗi còn lọt thuộc TODO-6/7 OMS, chưa viết lúc thử).

Trên lô chấm CAB-B01, TODO-5 ra 4 cờ, cả 4 đã mở video xác nhận là lỗi thật: `I-031` đến `I-034` trong `ket-qua/issue_list.csv`.

## Chỗ phải sửa hoặc soát lại trong code AI viết

1. **Sửa: cờ trùng cho `dao_trai_phai`.** Bản đầu xét riêng cặp mắt và cặp lông mày, nên cab_9002 frame 160–190
   ra 2 cờ cho cùng một lỗi. Grader không cộng cờ trùng, và người kiểm phải mở một đoạn hai lần.
   Đã sửa thành một cờ mỗi đoạn, chi tiết ghi rõ cặp nào bị đảo.
2. **Soát: điểm `outside=1` có `x` trống.** Kiểm tra code chỉ lấy điểm có `x` và `outside=0` khi tính trung bình.
   Ca D3 xác nhận không lỗi và không cờ nhầm.
3. **Soát: frame không có dòng điểm nào.** Code bỏ qua frame này thay vì cờ cả 7 skeleton là thiếu.
   Lý do: mặt khuất hẳn là chuyện của nhãn frame (`eye/mouth=occluded`), không phải lỗi cấu trúc skeleton.
   Lô luyện và lô chấm không có frame như vậy, nên quyết định này chưa ảnh hưởng kết quả.
4. **Chạy trên Windows:** in tiếng Việt ra console lỗi `UnicodeEncodeError`. Đặt `PYTHONIOENCODING=utf-8` trước khi chạy,
   không cần sửa code.

## Giới hạn

- Quy tắc trái/phải chỉ so x trung bình. Mặt quay ngang mạnh (head=left/right) vẫn giữ đúng thứ tự trên ảnh nên không cờ nhầm,
  nhưng nếu chỉ vài điểm bị tráo trong một skeleton thì trung bình có thể chưa đảo và script sẽ bỏ lọt.
- `thieu_skeleton` chỉ bắt skeleton thiếu **hẳn**. Skeleton thiếu vài điểm (ví dụ còn 4/8 điểm mắt) không bị cờ ở quy tắc này.
- Mọi cờ là câu hỏi cho người kiểm: phải mở frame bằng `src/xem.py dms` để quyết định sửa ID, đánh Occluded hay vẽ lại.
