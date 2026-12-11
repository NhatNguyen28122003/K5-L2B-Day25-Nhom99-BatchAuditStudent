# TK-1 · Lệch tọa độ mặt bằng (L-XY) toàn bộ lô lo1

- **Mã:** TK-1
- **Batch:** lo1
- **Mức:** nang
- **Trạng thái:** mở
- **Kiểu:** L-XY
- **Hiện tượng:** Toàn bộ 220 box (219 box trong 50 m) của `lo1` trên cả 6 frame và cả 3 class (`Car`, `Cyclist`, `Pedestrian`) bị dịch đồng loạt khoảng `(+0,38; −0,38) m` so với đám mây điểm LiDAR (`point_capture_gain = 1,511`, `opt_shift = 0,532 m`, độ lệch tâm điểm `Cyclist` `0,322 m`).
- **Bằng chứng:** `ket-qua/batch_report.json` (`batch_rule_xy`: `opt_fix_dx = -0.40`, `opt_fix_dy = +0.35`, `point_capture_gain = 1.511`, `e6_rate = 0.082`); `ket-qua/audit_log.csv` (4 lượt mở Vòng 2 của `P2` đều ghi `E7`, và 2 lượt xác minh Vòng 3 của `P3` sau sửa đều `OK`).
- **Ví dụ:** `s01f29:p8` (`Cyclist`, lệch `dx = −0,47 m, dy = +0,23 m`), `s01f29:p9` (`Cyclist`, lệch `dx = −0,41 m, dy = +0,54 m`), `s01f29:p13` (`Cyclist`, lệch `dx = −0,52 m, dy = +0,27 m`).
- **Tác động:** 220/220 box (`Car` 142, `Cyclist` 69, `Pedestrian` 9). Nếu Release trực tiếp, toàn bộ tâm 3D lệch `> 0,3 m` (lỗi `E7`), 18 box mất điểm rơi xuống `E6`, làm hỏng hoàn toàn bài toán định vị 3D.
- **Đề nghị:** Đội model/pipeline kiểm tra lại bước chuyển đổi hệ tọa độ (LiDAR → khung nhãn xuất JSON) và đồng bộ timestamp cho lô `lo1`.
- **Đã làm:** Nhóm đã áp dụng phép dịch `--dx -0.38 --dy 0.38` toàn lô vào `ket-qua/lo1_fixed.json` (220 box). Sau sửa, `point_capture_gain` giảm từ `1,511` về `1,004`, `cyclist_pts_offset` từ `0,322 m` về `0,011 m`, `E6` từ `18` còn `5` box; lô đạt QC (`11` box, 0 lỗi `nang`).
