# Biên bản đối chiếu QA · CAB-B01

Ngày: 09/12/2026. Người phụ trách theo phân công: Phạm Trần Anh, 2A202604057.
Phiên bản nền: `3f960a29754b634bf404a1d15c0b0484c78f4967`.

## Kiểm tra khả năng chạy lại

| Nội dung | Kết quả |
| --- | --- |
| Kiểm thử có sẵn | 15/15 đạt |
| Bộ thử TODO-5 | 5 ca sai tạo 5 cờ; 5 ca đúng tạo 0 cờ |
| Lô luyện, grader repo gốc | 39 cờ; precision bắt buộc 89,7%; recall 100% (26/26) |
| CAB-B01 | 55 cờ: hồ sơ 27, DMS 16, OMS 12; 48 cờ mức cao |
| Tái tạo report | Khớp toàn bộ dòng và chi tiết với report đã lưu |
| Mã quy tắc | Đều thuộc bảng mã QC |
| Issue list | 58 mã duy nhất; 55 dòng có mã script, 3 dòng ngoài cờ |
| Minh chứng | Không thiếu tệp ảnh được dẫn; đủ đối chiếu 12/12 cờ OMS cao theo ảnh, mã và annotation |
| Dữ liệu đầu vào | Không thay đổi so với bản repo gốc đã clone |

Các tệp report thử được tạo riêng, không ghi đè report chính. Kết quả lô luyện không phải kết quả chấm CAB-B01.

## Đối chiếu hồ sơ

| Issue | Bằng chứng đối chiếu | Kết luận |
| --- | --- | --- |
| I-001 | `cab_2019.mp4`, ghi chú “GPS tắt khi thu” | Không có tọa độ; giữ kết luận hợp lệ |
| I-002–I-003 | Tên `Nguyen_Van_An_ngap.mp4`; ghi chú `cab_2252.mp4` có cặp tọa độ | Lỗi danh tính trong metadata mô phỏng |
| I-004–I-005 | `cab_2033.mp4`, `cab_2275.mp4` là real, consent_id trống | Thiếu phiếu |
| I-006 | `cab_2094.mp4`: P002 nhưng C001 thuộc P001; C002 thuộc P002 và đủ điều kiện | Sai mã phiếu; kiểm lại liên kết trước khi sửa |
| I-007–I-011 | C021, P021, `trang_thai=da_rut`, ngày 2026-12-01 | 5 clip cần loại khỏi lô sử dụng theo quy trình |
| I-012–I-016 | C026 có `rut_lai=0` | 5 clip thiếu điều kiện phiếu |
| I-017–I-020 | C045 có `nguoi_tick=nhan_vien` | 4 clip chưa đáp ứng tự nguyện |
| I-021–I-023 | `syn_0001.png`–`syn_0003.png` ở test | Synthetic ở test |
| I-024 | P002: `cab_2074.mp4` ở train, 5 clip khác ở test | Rò rỉ theo người |
| I-025–I-027 | `khau_trang`: dem_ir 7, nang_gat 0, ham 8; mục tiêu mỗi ô 10 | Thiếu lần lượt 3, 10, 2 clip |
| I-028–I-030 | Tên viết thường có dấu chấm; tọa độ không có chữ GPS; biển số trong ghi chú | 3 lỗi ngoài cờ, giữ tách khỏi 55 cờ script |

## Đối chiếu ảnh và nhãn OMS

Các ảnh minh chứng tương ứng có trong `ket-qua/issue/`. Phạm Trần Anh đã xác nhận cá nhân kết quả kiểm chéo hồ sơ và OMS ngày 09/12/2026.

| Issue | Ảnh / annotation | Kết quả đối chiếu |
| --- | --- | --- |
| I-047 | 23 / 160 | Vai và hông đảo thứ tự L/R theo ảnh; giữ đề xuất sửa nhánh pose |
| I-048 | 26 / 180 | Điểm 14 đồng thời Occ/Out; tọa độ còn trong ảnh; giữ đề xuất Outside=0 và rà mức che |
| I-049 | 28 / 194 | 5 điểm Visible, còn mốc đầu, scope trống; cần UNCERTAIN_SCOPE |
| I-050 | 31 / 206 | Có box person và người trên ảnh nhưng không có dòng pose |
| I-051 | 17 / 117 | Dây chéo S2 thấy trên ảnh, chỉ có mặt nạ lap S2; bổ sung diagonal |
| I-052 | 19 / 131;132 | Hai mặt nạ lap S1 gần trùng trên cùng dây; giữ đề xuất loại bản nhân đôi sau rà polygon |
| I-053 | 21 / 146;145 | Mặt nạ diagonal tô qua cổ tay Visible; cần cắt vùng tay khỏi mặt nạ |
| I-054 | 33 / 219 | Ngực bị che, thiếu căn cứ fastened; sửa thuộc tính về unknown, không vẽ dây suy đoán |
| I-055 | 38 / 246 | Tâm hông thuộc S3, person đang S4, mặt nạ S3 đã có; sửa seat |
| I-056 | 3 / 15;18 | Hai người ở S5 và S4; person 18 bị gán S5; giữ cả hai box |
| I-057 | 9 / 51 | Hình mô phỏng ở vô-lăng theo mẫu người lớn, seat S1 đúng; giữ đề xuất rà/sửa age, không đổi ghế để bỏ cờ |
| I-058 | 12 / 85 | Thiếu khóa belt; dây chéo và ngang S2 nhìn thấy và có mặt nạ; giữ đề xuất fastened |

## Mẫu ngoài cờ và giới hạn

Chọn 5 image_id đầu tiên tăng dần không xuất hiện trong cờ OMS: 1, 2, 4, 5, 6. Đối chiếu ảnh có nhãn với COCO và pose. Kết quả chi tiết tại `mau_ngoai_co.csv`; chưa phát hiện lỗi bổ sung trong các thuộc tính và cấu trúc được kiểm. Đây là mẫu có chủ đích, không đủ để ước lượng tỷ lệ lỗi toàn lô. DMS chưa có mẫu đoạn ngoài cờ bổ sung.

54/55 cờ dẫn tới vấn đề được ghi nhận trong issue list (98,2%). Không diễn giải tỷ lệ này thành precision theo đúng loại lỗi: I-054 và I-055 có nguyên nhân khác tên cờ; một số cờ DMS cùng dẫn tới một lỗi gốc.

## Bàn giao

- Giữ quyết định đề xuất Rework theo Ô 4 và các issue đã dẫn.
- Phạm Trần Anh đã xác nhận cá nhân kết quả kiểm chéo ngày 09/12/2026; Lê Đức Thanh đã kiểm chéo và chốt báo cáo của Phạm Trần Anh theo xác nhận ngày 09/12/2026.
- Không chỉnh dữ liệu đầu vào của bài. Các việc sửa/xóa/thu bổ sung là đề xuất xử lý, không phải thao tác đã thực hiện.
- Ô 5 và việc nộp LMS do từng thành viên tự hoàn thành.
