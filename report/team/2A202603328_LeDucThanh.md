# Báo cáo cá nhân · Day 23

- MSSV: 2A202603328
- Họ và tên: Lê Đức Thanh
- Tên nhóm: (điền theo TEAM.md)

## Phần việc và bằng chứng

**1. Setup và phân công.** Tạo `.venv`, chạy bản gốc trên lô luyện CAB-L01: 30 cờ, precision bắt buộc 26,7%, recall 30,8%.
Chia việc cho 5 thành viên trong `TEAM.md`.

**2. TODO-1 · kiểm phiếu đồng ý (Ô 2)** trong `src/kiem_cabin.py`, hàm `todo1_hoso_phieu`.
Thay checker cơ bản (đã bỏ khỏi `main()`) bằng bốn bước theo thứ tự cho mỗi dòng manifest:

| Bước | Điều kiện | Mã quy tắc |
|---|---|---|
| 0 | `source` khác `real` thì bỏ qua: synthetic không có người thật, không cần phiếu | — |
| 1 | `consent_id` trống | `thieu_phieu` |
| 2 | Mã không có trong `phieu_dong_y.csv` | `phieu_khong_ton_tai` |
| 3 | `person_id` của phiếu khác `person_id` của clip | `phieu_sai_nguoi` |
| 4 | Thiếu một trong 6 ô tick, `nguoi_tick` khác `nguoi_tham_gia`, hoặc `trang_thai=da_rut` | `phieu_khong_hop_le` |

**3. TODO-2 · chia tập và ma trận phủ (Ô 1, Ô 3)**, hàm `todo2_hoso_chia_tap_ma_tran`.
Synthetic có `split=test` → `synth_trong_test`. Một `person_id` có clip thật ở cả train và test → `ro_ri_nguoi`
(báo theo mã người). Đếm clip thật theo (phụ kiện trong `nguoi_tham_gia.csv`, `light`); ô dưới
`muc_tieu_moi_o` → `o_thieu` với vị trí `<phu_kien>|<light>`.

**Kết quả trên lô luyện** (`cham_report`): phần hồ sơ bắt 11/11 lỗi bắt buộc, không có cờ nhầm từ TODO-1/2.
Toàn script sau TODO-1/2: precision bắt buộc 94,1%, recall 61,5% (16/26). Phần recall còn thiếu thuộc DMS/OMS (TODO-3–7 của các bạn khác).
Cờ nhầm duy nhất là `cab_2019` (chữ "GPS" không có toạ độ) của checker danh tính có sẵn.

**4. Xác nhận cờ hồ sơ trên CAB-B01.** Đối chiếu 27 cờ hồ sơ với bảng, ghi `ket-qua/issue_list.csv` I-001 đến I-030:

| Nhóm | Issue | Kết luận |
|---|---|---|
| Danh tính | I-001 – I-003 | 2 lỗi thật (tên thật trong tên file, toạ độ trong ghi chú); `cab_2019` hợp lệ |
| Thiếu phiếu | I-004, I-005 | `cab_2033` ("phiếu gửi sau"), `cab_2275` ("đã đồng ý miệng") |
| Phiếu sai người | I-006 | `cab_2094` của P002 ghi C001 (phiếu P001) |
| Phiếu không hợp lệ | I-007 – I-020 | C021 đã rút (5 clip), C026 thiếu tick `rut_lai` (5 clip), C045 do `nhan_vien` tick (4 clip) |
| Chia tập | I-021 – I-024 | `syn_0001`–`0003` ở test; P002 có 1 clip train, 5 clip test |
| Ma trận | I-025 – I-027 | `khau_trang` × `dem_ir` 7, × `nang_gat` 0, × `ham` 8, mục tiêu 10 |
| Kiểm tay ngoài cờ | I-028 – I-030 | Lỗi danh tính script không bắt (xem dưới) |

## Điều rút ra

**Cờ cần kiểm tay: `cab_2019` (I-001).** Checker danh tính có sẵn cờ mọi `ghi_chu` chứa chữ "GPS". Mở dòng manifest
thì ghi chú là "GPS tắt khi thu": không có toạ độ nên không lộ vị trí, tôi ghi `hop_le` và giữ nguyên. Cờ chỉ là câu hỏi,
kết luận phải dựa trên nội dung ô, không dựa trên từ khoá.

**Lỗi có thể bỏ lọt: danh tính không theo mẫu.** Khi đọc toàn bộ cột `ghi_chu` và tên file ngoài các dòng bị cờ, tôi thấy ba lỗi
script không bắt: tên `tran.thi.binh_dms03.mp4` viết thường có dấu chấm (I-028), toạ độ `21.0131, 105.7768` không kèm chữ
GPS ở `cab_2078` (I-029), và biển số `30A-512.34` ở `cab_2276` (I-030). Regex hiện tại chỉ bắt `Ho_Ten` viết hoa và chữ GPS.
Cách xử lý: nhóm ghi các ca này vào phần "rủi ro đã biết" của Ô 4; nếu còn thời gian, viết `tuychon_danh_tinh_nang_cao` bắt
mẫu tên viết thường, cặp số thập phân dạng toạ độ và mẫu biển số, đồng thời bỏ cờ khi ghi chú chỉ có "GPS tắt".

**Một điểm thiết kế:** một phiếu lỗi kéo theo nhiều clip (C021 có 5 clip). Script báo theo từng file để người xử lý biết chính xác
clip nào phải xoá hoặc tạm giữ; grader chỉ tính một lần cho mỗi lỗi và xếp các cờ còn lại vào "trùng", nên không làm giảm precision.
