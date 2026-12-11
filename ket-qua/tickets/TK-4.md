# TK-4 · Nâng cao độ toàn bộ lô lo6 (+0,44 m) so với mặt đường (L-Z)

- **Mã:** TK-4
- **Batch:** lo6
- **Mức:** nang
- **Trạng thái:** mở
- **Kiểu:** L-Z
- **Hiện tượng:** Toàn bộ 192 box của `lo6` trên cả 6 frame và cả 3 class (`Car` 128, `Cyclist` 59, `Pedestrian` 5) bị bay cao hơn mặt đường khoảng `+0,44 m`: trung vị `base − ground_z` đạt `+0,518 m` ở `Car` (`base = −1,230 m` so với chuẩn `−1,74 m`), `+0,555 m` ở `Cyclist` (`base = −0,890 m`), tổng cộng `135/192` (`70,3%`) box bị cờ `E2`.
- **Bằng chứng:** `ket-qua/batch_report.json` (`batch_rule_base`: `e2_rate_car = 0.778`, `e2_rate_cyclist = 0.714`); đỉnh box cao hơn phân vị 98% đám mây điểm nóc xe tới `+0,496 m` (so với `+0,087–0,127 m` ở lô sạch); `ket-qua/audit_log.csv` dòng 30–36 (4 lượt Vòng 2 của `P1` xác nhận `E2`, 3 lượt Vòng 3 của `P2` xác minh sau sửa `OK`).
- **Ví dụ:** `s01f43:p10` (`Car`, `1 357` điểm, `base = −1,29 m`, `ground = −1,81 m`, lệch `+0,53 m`), `s01f43:p7` (`Cyclist`, `151` điểm, lệch `+0,56 m`), `s02f34:p7` (`Car`, `40` điểm, lệch `+0,52 m`), `s03f57:p4` (`Car`, `887` điểm, lệch `+0,50 m`).
- **Tác động:** 192/192 box trong `lo6`. Mọi box bị lệch tâm 3D quá `0,3 m` theo trục z, cắt mất phần bánh xe và làm sai hoàn toàn hình chiếu 2D xuống ảnh camera.
- **Đề nghị:** Kiểm tra lại tham số hiệu chuẩn chiều cao gắn LiDAR (`extrinsic z`) hoặc hằng số bù mặt đất khi chạy inference cho lô `lo6`.
- **Đã làm:** Nhóm đã hạ cao độ toàn lô bằng `--dz -0.44` vào `ket-qua/lo6_fixed.json` (192 box). Sau sửa, `median_base_car` về `−1,670 m` (`base − ground = +0,078 m`), `median_base_cyclist` về `−1,330 m` (`base − ground = +0,115 m`), cờ `E2` giảm mạnh từ `135` xuống `71`; QC 11 box chỉ còn 1 lỗi lẻ `E2` (`Release`).
