# TK-3 · Thu nhỏ kích thước toàn bộ class Car (~0,85×) trên lô lo4

- **Mã:** TK-3
- **Batch:** lo4
- **Mức:** nang
- **Trạng thái:** mở
- **Kiểu:** L-SIZE
- **Hiện tượng:** Toàn bộ 135 box `Car` trong `lo4` bị thu nhỏ đồng đều khoảng `0,85–0,86×` trên cả 3 chiều (`median l × w × h = 3,54 × 1,49 × 1,27 m` so với `4,05 × 1,73 × 1,49 m` ở các lô PointPillars sạch), khiến `0,0%` (`0/135`) nằm trong Bảng 4.3 và `35,6%` (`48/135` box `Car`, tổng toàn lô `49` cờ `E3`) vi phạm `E3`.
- **Bằng chứng:** `ket-qua/batch_report.json` (`batch_rule_size`: `inside_4_3_car = 0.0`, `e3_rate_car = 0.356`, trong khi `Cyclist` vẫn đạt `inside_4_3_cyclist = 0.967`); điểm LiDAR nóc xe nhô ra ngoài trần box (`top − z98 = −0,127 m`) trong khi đáy vẫn sát mặt đường (`base − ground = +0,091 m`); `ket-qua/audit_log.csv` dòng 19–25 (Vòng 2 `P4` kiểm tra 3 `Car` lỗi `E3` và 1 `Cyclist` `OK`; Vòng 3 `P5` xác minh 3 `Car` sau sửa `OK`).
- **Ví dụ:** `s02f06:p26` (`Car`, `315` điểm, `3,02 × 1,41 × 1,24 m`, `base − g = −0,06 m`), `s02f27:p23` (`Car`, `143` điểm, `3,25 × 1,41 × 1,18 m`), `s03f52:p4` (`Car`, `66` điểm, `3,18 × 1,43 × 1,28 m`), `s02f06:p13` (`Car`, `3,03 × 1,42 × 1,20 m`).
- **Tác động:** 135/135 box `Car` trong `lo4`. Nếu Release trực tiếp, toàn bộ kích thước ô tô bị co nhỏ vượt ngưỡng `> 0,2 m` mỗi cạnh, gây sai lệch ước lượng khoảng trống an toàn và IoU 3D.
- **Đề nghị:** Kiểm tra cấu hình kích thước anchor hoặc bước hậu xử lý nhân hệ số kích thước cho class `Car` trước khi xuất pre-label.
- **Đã làm:** Nhóm đã phóng to lại `Car` với `--class Car --scale-l 1.17 --scale-w 1.17 --scale-h 1.17 --keep-base` vào `ket-qua/lo4_fixed.json` (135 box). Sau sửa, trung vị `Car` phục hồi về `4,14 × 1,74 × 1,49 m`, tỉ lệ trong Bảng 4.3 tăng từ `0,0%` lên `60,7%`, `Car E3` giảm từ `48` còn `1` box (toàn lô `49 → 2`), `E6` giảm từ `9` còn `3` box; QC 10 box đạt `0` lỗi chính (`Release`).
