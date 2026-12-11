# Kế hoạch kiểm định · Nhóm N99

*Thống kê đầu vào từ `python check_setup.py --data data --counts` (chưa mở box):*
- `lo1`: 6 frame — Car 142, Cyclist 69, Pedestrian 9 (tổng 220)
- `lo2`: 6 frame — Bus 4, Car 82, Cyclist 34, Pedestrian 14, Truck 11 (tổng 145)
- `lo3`: 6 frame — Car 138, Cyclist 38, Pedestrian 7 (tổng 183)
- `lo4`: 6 frame — Car 135, Cyclist 30, Pedestrian 5 (tổng 170)
- `lo5`: 6 frame — Car 123, Cyclist 49, Pedestrian 10 (tổng 182)
- `lo6`: 6 frame — Car 128, Cyclist 59, Pedestrian 5 (tổng 192)

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (`L-Z` – Sai độ cao toàn lô):** Một trong các lô PointPillars (`lo1`, `lo3`, `lo4`, `lo5`, `lo6`) có thể bị dịch trục z (box lơ lửng hoặc chìm xuống đất) do sai lệch hiệu chuẩn chiều cao cảm biến hoặc hậu xử lý. **Bác bỏ nếu** mọi class có `n ≥ 10` trong lô đều có `|median(base) − REF_BASE| ≤ 0,35 m` hoặc `|median(base − ground_z)| ≤ 0,35 m`, và xác minh 3 box góc nhìn bên không thấy lơ lửng/chìm đồng loạt.
- **H2 (`L-SIZE` – Sai kích thước theo class):** Một lô bị nhân sai hệ số kích thước `(l, w, h)` trên class đông nhất (`Car`, `n = 61–142`) khiến đa số box lệch khỏi Bảng 4.3. **Bác bỏ nếu** mọi class có `n ≥ 15` có tỉ lệ nằm trong Bảng 4.3 `≥ 20%` và tỉ lệ cảnh báo `E3 < 25%`.
- **H3 (`L-XY` – Lệch tọa độ mặt bằng):** Một lô bị dịch chuyển đồng loạt `(dx, dy)` so với đám mây điểm LiDAR do lỗi đồng bộ/biến đổi hệ tọa độ, làm tăng số box ít điểm (`E6`) và lệch tâm đám mây điểm. **Bác bỏ nếu** phép dịch tối ưu `(dx, dy)` toàn lô có độ dịch `< 0,30 m` hoặc mức tăng tỉ lệ điểm trong box `< 20%` (`point_capture_gain < 1,20`), và độ lệch tâm điểm của `Cyclist` `< 0,15 m`.
- **H4 (`L-YAW` – Ngược hướng 180° trên Cyclist):** Class `Cyclist` (`n = 30–69`) dễ bị đảo ngược đầu–đuôi do hình dạng đối xứng trên LiDAR. **Bác bỏ nếu** tỉ lệ `Cyclist` ngược hướng `> 135°` so với `Car` song song gần nhất trong bán kính 8 m `< 60%` (hoặc tỉ lệ ngược chiều làn giao thông `< 65%`) và kiểm tra ảnh camera không thấy ngược hướng đồng loạt.
- **H5 (`lo2` là lô khác nguồn/nhãn sạch, không phải lỗi cả lô):** `lo2` có thêm `Truck` (11), `Bus` (4) và số lượng `Car` ít hơn (`82` so với `123–142`). Nhóm không kết luận `lo2` hỏng chỉ vì khác phân bố class. **Bác bỏ nếu** script phát hiện một chỉ số `L-*` vượt ngưỡng và mở box xác nhận lỗi lặp trên cả class.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
| --- | --- | --- | --- |
| Trung vị đáy box `z − h/2` và `median(base − ground_z)` | Car, Cyclist, Pedestrian, Truck, Bus (`n ≥ 10`) | `REF_BASE` trong README & mặt đất quanh box `ctx.ground_z` | Cả `|base − REF_BASE| > 0,35 m` và `|base − ground_z| > 0,35 m` (`L-Z`) |
| Trung vị `(l, w, h)`, tỉ lệ trong Bảng 4.3, tỉ lệ `E3` | Car, Cyclist, Truck, Pedestrian (`n ≥ 15`) | Bảng 4.3 (`SIZES`) và các lô còn lại | `inside_4_3 < 0,20` và (`e3_rate ≥ 0,25` hoặc ≥ 2 chiều ngoài Bảng 4.3) (`L-SIZE`) |
| Phép dịch `(dx, dy)` tối ưu tăng tỉ lệ điểm trên mặt đất lọt vào box + độ lệch tâm điểm `Cyclist` | Toàn lô (`n ≥ 15`) & `Cyclist` (`n ≥ 15`) | Đám mây điểm LiDAR trên mặt đất (`z > ground_z + 0,25`) | `point_capture_gain ≥ 1,20`, `opt_shift ≥ 0,30 m`, và `cyclist_pts_offset ≥ 0,15 m` (`L-XY`) |
| Tỉ lệ `Cyclist` ngược hướng `> 135°` so với `Car` gần nhất trong 8 m & tỉ lệ ngược chiều làn | Cyclist (`n ≥ 15`, `n_par ≥ 8`) | `Car` song song trong 8 m (`ctx.neighbors`) & chiều lưu thông làn | `opp_par_car_8m ≥ 0,60`, `opp_135_8m ≥ 0,40`, `lane_opp ≥ 0,65` (`L-YAW`) |
| Tỉ lệ box bị cờ `E2`, `E3`, `E6` | Toàn lô và từng class | So sánh chéo giữa 6 lô | Dấu hiệu hỗ trợ chẩn đoán & khoanh vùng box cần mở |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
| --- | ---: | ---: | ---: | ---: | ---: |
| lo1 | 0 | 4 | 3 | 1 | 8 |
| lo2 | 0 | 4 | 0 | 1 | 5 |
| lo3 | 0 | 4 | 3 | 1 | 8 |
| lo4 | 0 | 3 | 3 | 1 | 7 |
| lo5 | 0 | 4 | 0 | 0 | 4 |
| lo6 | 0 | 4 | 3 | 1 | 8 |
| **Cộng** | **0** | **23** | **12** | **5** | **40** |

Cách rút box: Với lô bị script cảnh báo, mở tối đa 3–4 box bị cờ nặng nhất (ưu tiên phân bố trên ≥ 2 frame khác nhau) ở Vòng 2 để xác nhận kiểu lỗi và hướng dịch/xoay; sau khi sửa, mở 2–3 box **khác** ở Vòng 3 để xác minh. Với lô không bị cảnh báo (`L-NONE`), mở 4 box ngẫu nhiên/nghi ngờ nhẹ (kèm kiểm tra nhóm nhỏ như `Pedestrian`) để tránh bỏ sót.

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một batch: mở tối đa **3–4 box** (xem góc nhìn bên với `L-Z`/`L-SIZE`, góc nhìn trên BEV với `L-XY`, và ảnh camera với `L-YAW`) để xác nhận trước khi sửa cả batch.
- Coi batch không có lỗi hàng loạt (`L-NONE`) khi không có quy tắc `batch_rule_*` nào vượt ngưỡng **và** mở ngẫu nhiên 4 box không phát hiện cùng một lỗi hệ thống lặp trên `≥ 3/4` box.
- Kết luận là lỗi hàng loạt (`L-*`) khi script vượt ngưỡng rõ rệt so với các lô còn lại **và** ≥ 3/3 (hoặc ≥ 3/4) box mở kiểm chứng đều lặp cùng một hướng/kiểu sai lệch. Dừng sửa khi `batch_report_sau_sua.json` hết cờ lô và mở lại ≥ 2 box khác ở Vòng 3 xác nhận đã khớp.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- thay đổi 15:35: siết ngưỡng `batch_rule_xy` từ `gain ≥ 1,08` lên `gain ≥ 1,20` kèm kiểm tra `cyclist_pts_offset ≥ 0,15 m` và siết `batch_rule_base` lên `0,35 m` vì bản chạy đầu tiên báo nhầm phụ `L-XY` trên `lo4` (do box `Car` bị thu nhỏ 0,85×) và báo nhầm `L-Z` trên `Cyclist` của `lo1` sau sửa (do độ dốc vỉa hè làm `base − ground_z = 0,316 m` dù tâm điểm bên trong box hoàn toàn khớp).
