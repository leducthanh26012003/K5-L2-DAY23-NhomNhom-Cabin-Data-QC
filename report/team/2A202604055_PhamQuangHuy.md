# Báo cáo cá nhân · Day 23

- MSSV: **2A202604055**
- Họ và tên: **Phạm Quang Huy**
- Tên nhóm: nhomnhom
- Level/lớp: **L2**
- Người kiểm chéo theo phân công: **Phạm Trần Anh** (đã xác nhận kết quả kiểm chéo ngày 09/12/2026)

## Phần việc và bằng chứng

Theo [TEAM.md](../../TEAM.md), em phụ trách TODO-6 về mặt nạ dây an toàn, TODO-7 về pose 17 điểm và xác nhận toàn bộ cờ OMS mức cao. Em sử dụng AI hỗ trợ giải thích quy tắc, hoàn thiện code, đối chiếu dữ liệu và tổng hợp issue. Em đã trực tiếp mở 9 ảnh thuộc TODO-6/7; 3 cờ Bài 1 được rà soát bổ sung với hỗ trợ AI từ ảnh, nhãn JSON và bảng pose.

### 1. TODO-6: kiểm mặt nạ dây an toàn

Hàm `todo6_bai2_mat_na()` trong [src/kiem_cabin.py](../../src/kiem_cabin.py) thực hiện ba quy tắc:

- `thieu_mat_na`: person có `belt=fastened` nhưng không có mặt nạ `part=diagonal` cùng ghế trong cùng ảnh.
- `mat_na_phu_tay`: cổ tay 10 hoặc 11 có tọa độ, Visible và nằm trong mặt nạ dây chéo của ghế tương ứng.
- `mat_na_trung`: hai mặt nạ giao nhau hơn 30% diện tích mặt nạ nhỏ hơn, mỗi cặp chỉ báo một lần.

Polygon được vẽ thành mặt nạ nhị phân bằng Pillow và so pixel bằng NumPy. Quy tắc dùng vùng segmentation thực tế, không dùng giao bounding box hoặc IoU để thay cho tỷ lệ giao trên mặt nạ nhỏ hơn. Các điểm Occluded, Outside hoặc thiếu tọa độ không được dùng làm bằng chứng mặt nạ phủ cổ tay.

Bằng chứng kiểm thử: [tests/test_todo6.py](../../tests/test_todo6.py) có 7 bài kiểm thử, gồm ranh giới đúng 30% và trên 30%, mặt nạ nhiều polygon, cổ tay không Visible, sai ghế/khác ảnh và mặt nạ rỗng. Bộ kiểm thử toàn repo gồm 15 bài đã chạy đạt.

### 2. TODO-7: kiểm pose 17 điểm

Hàm `todo7_bai4_pose()` trong [src/kiem_cabin.py](../../src/kiem_cabin.py) kiểm:

- `thieu_pose`: person không có skeleton trong bảng pose.
- `pose_occ_out`: một điểm đồng thời có `occluded=1` và `outside=1`.
- `pose_thieu_scope`: còn mốc đầu trong các điểm 1–5, dưới 6 điểm Visible nhưng chưa có `UNCERTAIN_SCOPE`.
- `pose_dao_lr`: thứ tự vai hoặc hông không đúng quy ước trái/phải theo ảnh: `x(7) < x(6)` và `x(13) < x(12)`.

Không áp dụng điều kiện trái/phải theo tọa độ x cho cổ tay vì khoanh tay là trường hợp hợp lệ. Các điểm Outside hoặc thiếu tọa độ không được đưa vào phép so vị trí.

### 3. Kết quả chạy và xác nhận cờ

Trên CAB-L01, phiên bản hoàn thành riêng phần OMS trước khi tích hợp TODO-3/4/5 của nhóm tạo **31 cờ**, đạt precision bắt buộc **87,0%** và recall bắt buộc **76,9%** theo `cham_report.py`. Đây là chỉ số của toàn script tại thời điểm hoàn thành phần OMS, không phải chỉ số riêng của em hoặc kết quả chấm CAB-B01. Checker đã bắt được hai lỗi Bài 2 và hai lỗi pose bắt buộc có trong đáp án lô luyện.

Sau khi tích hợp TODO-3/4/5 và phần MAR/kịch bản của nhóm, bộ 15 kiểm thử vẫn đạt; bộ thử TODO-5 tạo đúng 5 cờ cho 5 ca sai và 0 cờ cho 5 ca đúng. Lô luyện tạo **39 cờ**, đạt precision bắt buộc **89,7%** và recall bắt buộc **100,0%** (26/26 lỗi bắt buộc). Report chính [ket-qua/report_CAB-B01.csv](../../ket-qua/report_CAB-B01.csv) đã được tái tạo từ code tích hợp, gồm **55 cờ**, trong đó vẫn có **12 cờ OMS mức cao**. Đây không phải kết quả chấm CAB-B01 vì lô này không có đáp án công khai.

Trước khi tích hợp code của nhóm, trên CAB-B01, report thử `local/report_Huy.csv` có **41 cờ**, trong đó có **12 cờ OMS mức cao**. Cả 12 cờ đã có dòng đối chiếu trong [ket-qua/issue_list.csv](../../ket-qua/issue_list.csv), từ **I-047 đến I-058**. Các mã OMS được đổi từ I-031–I-042 sang I-047–I-058 khi tích hợp để giữ nguyên mã issue DMS của nhóm và tránh trùng mã. Bảng dưới tóm tắt kết luận hiện tại và việc đề xuất xử lý; Phạm Trần Anh đã xác nhận cá nhân kết quả kiểm chéo các mục ngày 09/12/2026.

| Issue | Ảnh / annotation | Kết quả đối chiếu và việc cần làm | Bằng chứng |
| --- | --- | --- | --- |
| I-047 | 23 / `160` | Vai, hông đảo trái/phải; sửa các cặp điểm theo ảnh và rà lại cùng nhánh tay/chân. | [Ảnh pose 23](../../ket-qua/issue/oms_0023_pose.png) |
| I-048 | 26 / `180` | Điểm 14 vừa Occluded vừa Outside; gối bị che nhưng còn trong ảnh, cần sửa trạng thái. | [Ảnh pose 26](../../ket-qua/issue/oms_0026_pose.png) |
| I-049 | 28 / `194` | Chỉ 5 điểm Visible, còn mốc đầu nhưng scope trống; bổ sung `UNCERTAIN_SCOPE`. | [Ảnh pose 28](../../ket-qua/issue/oms_0028_pose.png) |
| I-050 | 31 / `206` | Có box person nhưng không có dòng pose; bổ sung skeleton với trạng thái theo khả năng quan sát. | [Ảnh pose 31](../../ket-qua/issue/oms_0031_pose.png) |
| I-051 | 17 / `117` | Dây chéo S2 nhìn thấy nhưng thiếu segmentation; bổ sung mặt nạ diagonal S2. | [Ảnh mặt nạ 17](../../ket-qua/issue/oms_0017_mask.png) |
| I-052 | 19 / `131;132` | Hai mặt nạ lap S1 phủ cùng dây, giao 91,6% diện tích mặt nạ nhỏ hơn; giữ một bản đúng. | [Ảnh mặt nạ 19](../../ket-qua/issue/oms_0019_mask.png) |
| I-053 | 21 / `146;145` | Mặt nạ dây chéo phủ cổ tay Visible số 10; cắt phần tay khỏi mặt nạ. | [Ảnh mặt nạ 21](../../ket-qua/issue/oms_0021_mask.png) |
| I-054 | 33 / `219` | Cờ thiếu mặt nạ nhưng ngực bị che, chưa đủ căn cứ `fastened`; đề xuất sửa `belt=unknown`. | [Ảnh mặt nạ 33](../../ket-qua/issue/oms_0033_mask.png) |
| I-055 | 38 / `246` | Tâm hông thuộc S3, person bị gán S4; sửa seat thành S3, giữ mặt nạ S3 đã có. | [Ảnh mặt nạ 38](../../ket-qua/issue/oms_0038_mask.png) |
| I-056 | 3 / `15;18` | Hai người ở hai ghế khác nhau; person 18 bị gán S5 thay vì S4, cần sửa seat và giữ cả hai box. | [Ảnh Bài 1 số 3](../../ket-qua/issue/oms_0003_bai1.png) |
| I-057 | 9 / `51` | Hình vẽ người lớn ở S1 nhưng nhãn `age=child`; cần kiểm chéo tuổi và sửa age, giữ seat S1 đúng vị trí. | [Ảnh Bài 1 số 9](../../ket-qua/issue/oms_0009_bai1.png) |
| I-058 | 12 / `85` | Thiếu khóa `belt`; ảnh thấy dây chéo và ngang S2, đề xuất bổ sung `fastened`. | [Ảnh Bài 1 số 12](../../ket-qua/issue/oms_0012_bai1.png) |

Mỗi issue đã ghi mã quy tắc, vị trí annotation, ảnh hoặc tọa độ, điều khoản guideline, quyết định, người xử lý và việc cần làm. Các quyết định hiện được ghi `loi_that` sau đối chiếu. Đây là kết quả kiểm tra và đề xuất sửa; dữ liệu đầu vào của bài được giữ nguyên.

Các lệnh dùng để chạy lại khi đã cài dependency, thực hiện tại thư mục gốc repo:

```sh
python -m unittest discover -s tests -v
python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv
python src/kiem_cabin.py lo/CAB-B01 --out local/report_Huy.csv
```

## Điều rút ra

Em rút ra rằng tên cờ chỉ mô tả dấu hiệu máy phát hiện, chưa chỉ ra chắc chắn chỗ cần sửa. Ví dụ **I-055, ảnh 38**, script báo `thieu_mat_na` vì người được gán ghế S4 không có mặt nạ dây cùng ghế. Khi đối chiếu ảnh, pose và sơ đồ ghế, tâm hông là **(958,75; 319,45)**, thuộc S3; mặt nạ dây S3 đã tồn tại. Cần sửa `seat` của người, không vẽ thêm dây S4. Tương tự, **I-054** cần kiểm lại `belt=fastened` khi ngực bị che, không suy đoán mặt nạ sau vùng che.

Em cũng hiểu rằng `can_review=true` của trẻ là hàng chờ người phụ trách xem, không phải lỗi tự thân. Các cờ trùng ghế cần phân biệt nhãn seat sai với trường hợp hợp lệ như người lớn bế trẻ; không xóa box chỉ vì script báo trùng.

Giới hạn của phần kiểm hiện tại là cổ tay chỉ đại diện một điểm nên có thể bỏ lọt mặt nạ phủ phần khác của tay. Ngưỡng giao mặt nạ tạo ứng viên cần kiểm, không tự quyết định xóa annotation. Quy tắc trái/phải ở vai và hông cũng không đánh giá đầy đủ chất lượng vị trí của cả skeleton. Việc đã phủ đủ 12 cờ OMS mức cao của phiên bản hiện tại không chứng minh lô không còn lỗi ngoài cờ.

Em chưa triển khai hàm OMS nâng cao tùy chọn. Trước khi bàn giao cuối, kết quả kiểm chéo đã được Phạm Trần Anh xác nhận ngày 09/12/2026; cần rà lại cờ OMS nếu script tích hợp thay đổi. Report chính đã được tái tạo khi tích hợp để Thanh tiếp tục soát hồ sơ nhóm. Ô 5 tự chấm đã tạo trong `local/`; em còn cần bổ sung bằng chứng cá nhân Day 16–20 và nộp riêng trên LMS theo hướng dẫn của lớp.
