# TK-2 · Đảo ngược hướng 180° toàn bộ class Cyclist trên lô lo3

- **Mã:** TK-2
- **Batch:** lo3
- **Mức:** nang
- **Trạng thái:** mở
- **Kiểu:** L-YAW
- **Hiện tượng:** Toàn bộ 38 box `Cyclist` của `lo3` bị xoay ngược đầu–đuôi `180°` (`π rad`), khiến `72,7%` (`8/11`) ngược hướng `> 135°` với `Car` song song gần nhất trong 8 m và `85,7%` (`18/21`) ngược chiều lưu thông làn (`y < −2` quay `−X`: `9/10`; `y > +2` quay `+X`: `9/11`).
- **Bằng chứng:** `ket-qua/batch_report.json` (`batch_rule_yaw`: `opp_135_rate_8m = 0.412`, `opp_par_car_8m_rate = 0.727`, `lane_opp_rate = 0.857`), kèm `ket-qua/audit_log.csv` dòng 12–18 (4 lượt mở Vòng 2 của `P3` đối chiếu ảnh `cam01`/`cam06`/`cam07`/`cam08` đều thấy xe hai bánh quay ngược `180°`, và 3 lượt Vòng 3 của `P4` đối chiếu `cam06`/`cam08` sau sửa đều xác nhận khớp đầu xe `OK`).
- **Ví dụ:** `s03f14:p17` (`Cyclist`, `cam01`, ngược `177,1°` so với `Car p4` cùng làn), `s03f45:p3` (`Cyclist`, `cam01`/`cam07`, ngược `175,7°` so với `Car p39`), `s04f59:p14` (`Cyclist`, `cam06`, `193` điểm, người đạp xe làn đối diện đi sang trái nhưng `yaw` gốc `2,0°` quay ngược `180°`), `s05f24:p9` (`Cyclist`, `cam08`, `297` điểm, xe máy điện xanh dương đi sang trái nhưng `yaw` gốc `184,4°` quay ngược `174,5°` so với `Car p4`).
- **Tác động:** 38/38 box `Cyclist` trong `lo3` (trong khi 138 box `Car` bình thường). Nếu Release trực tiếp, toàn bộ dự đoán hướng chuyển động xe hai bánh bị ngược chiều `180°`, cực kỳ nguy hiểm cho bài toán dự báo quỹ đạo.
- **Đề nghị:** Đội model kiểm tra quy ước dấu/góc `yaw` (+π) ở nhánh giải mã hướng (direction classifier) của class `Cyclist` trong pipeline pre-label.
- **Đã làm:** Nhóm đã xoay toàn bộ `Cyclist` thêm `--class Cyclist --dyaw 3.1416` vào `ket-qua/lo3_fixed.json` (38 box). Sau sửa, `opp_par_car_8m_rate` giảm từ `72,7%` xuống `27,3%`, `lane_opp_rate` từ `85,7%` xuống `14,3%`; QC 9 box đạt `Release`.
