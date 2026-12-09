# Báo cáo cá nhân · Day 23

- MSSV: 2A202604057
- Họ và tên: Phạm Trần Anh
- Tên nhóm: NhomNhom
- Level/lớp: L2
- Phần việc: Reviewer/QA, tổng hợp issue list, mẫu ngoài cờ, Ô 4 và quyết định lô.
- Người kiểm chéo theo phân công: Lê Đức Thanh; đã kiểm chéo và chốt báo cáo theo xác nhận của Phạm Trần Anh ngày 09/12/2026.

## Phần việc và bằng chứng

### 1. Rà soát tính nhất quán của bài nộp

Kết quả kiểm tra phiên bản nền `3f960a2` và các hồ sơ tổng hợp kèm theo:

- Bộ kiểm thử có sẵn đạt 15/15; bộ thử TODO-5 tạo 5 cờ cho 5 ca sai và 0 cờ cho 5 ca đúng.
- CAB-L01 tạo 39 cờ. Đối chiếu bằng grader của repo gốc: precision bắt buộc 89,7%, recall 100% (26/26). Đây là kết quả lô luyện, không phải điểm CAB-B01.
- Chạy lại CAB-B01 tạo 55 cờ; tất cả dòng, kể cả chi tiết, khớp với `ket-qua/report_CAB-B01.csv`.
- `ket-qua/issue_list.csv` có 58 issue, không trùng mã: 55 dòng đối chiếu cờ script và 3 lỗi ngoài cờ I-028–I-030. Các trường bắt buộc có nội dung và đường dẫn ảnh được dẫn đều tồn tại.
- Mã quy tắc trong report đều có trong `docs/ma-quy-tac.md`; 12/12 cờ OMS mức cao có issue khớp ảnh, quy tắc và annotation.
- Dữ liệu `lo/` và `luyen/` giữ nguyên so với bản repo gốc đã clone.

Bằng chứng tổng hợp: [biên bản QA](../../ket-qua/kiem_tra_qa.md), [report](../../ket-qua/report_CAB-B01.csv), [issue list](../../ket-qua/issue_list.csv).

### 2. Đối chiếu hồ sơ và OMS

Phần hồ sơ I-001–I-030 được đối chiếu theo khóa file, mã người, mã phiếu và cột trong bảng. Các ca cần chú ý gồm: C021 đã rút đồng ý; C026 thiếu tick `rut_lai`; C045 do `nhan_vien` tick; P002 xuất hiện ở cả train/test; ba ô `khau_trang` thiếu 3, 10 và 2 clip so với mục tiêu 10.

Phần OMS có 12 ảnh minh chứng cho I-047–I-058. Kết quả đối chiếu ảnh và nhãn được ghi trong biên bản QA, phân biệt dấu hiệu máy báo với nguyên nhân cần sửa. Việc đối chiếu không thay đổi dữ liệu đầu vào. Phạm Trần Anh đã xác nhận cá nhân kết quả kiểm chéo hồ sơ và OMS ngày 09/12/2026.

### 3. Mẫu ngoài cờ

Mẫu bổ sung gồm 5 ảnh OMS không có cờ trong report: 1, 2, 4, 5, 6; chọn theo thứ tự image_id tăng dần. Có đối chứng người lớn thắt dây, trẻ có `can_review=true`, người không thắt dây và ảnh chỉ có vật thể. Kết quả: chưa phát hiện lỗi bổ sung trong phạm vi kiểm seat, thuộc tính person, dây nhìn thấy, sự hiện diện và thứ tự vai/hông của pose. Bảng kết quả và ảnh ở `ket-qua/mau_ngoai_co.csv` và `ket-qua/issue/qa_oms_*.png`.

Mẫu nhỏ, chọn có chủ đích nên không dùng 0/5 để suy ra toàn lô không còn lỗi. Chưa bổ sung mẫu đoạn DMS ngoài cờ.

### 4. Ô 4 và quyết định lô

[Ô 4](group_report.md) tổng hợp 27 cờ hồ sơ, 16 cờ DMS và 12 cờ OMS. Quyết định đề xuất là **Rework**, dựa trên các vấn đề phiếu đồng ý, danh tính, rò rỉ chia tập và lỗi nhãn đã có mã issue. Chỉ số 54/55 là tỷ lệ cờ dẫn tới một lỗi sau đối chiếu theo issue list; không thay thế precision theo mã quy tắc của grader.

## Điều rút ra

I-055 minh họa vì sao không sửa dữ liệu theo tên cờ. Máy báo `thieu_mat_na` ở ảnh 38, person #246, nhưng tâm hông (958,75; 319,45) thuộc S3 trong sơ đồ ghế, còn person bị gán S4. Mặt nạ diagonal #247 và lap #248 của S3 đã có. Hướng xử lý là sửa `seat` về S3; vẽ thêm mặt nạ S4 sẽ tạo lỗi mới.

I-054 cũng là cờ thiếu mặt nạ nhưng vùng ngực bị che nên không đủ căn cứ `belt=fastened`. Cần dùng `unknown`, không suy đoán dây sau vật che. Một cờ hữu ích để tìm lỗi vẫn có thể chỉ sai loại lỗi, vì vậy phải báo riêng tỷ lệ phát hiện đối tượng có vấn đề và độ chính xác của mã lỗi.

## Việc cần hoàn tất trước khi nộp

- Đã xác nhận cá nhân kết quả kiểm chéo hồ sơ/OMS ngày 09/12/2026; Lê Đức Thanh đã kiểm chéo và chốt báo cáo theo xác nhận ngày 09/12/2026.
- Bổ sung mẫu đoạn DMS ngoài cờ nếu có thời gian; giữ rõ giới hạn nếu chưa thực hiện.
- Tự điền điểm và bằng chứng Day 16–23 trong Ô 5, nộp riêng trên LMS; nộp URL fork bằng tài khoản cá nhân.
