# Ghi chú script · Nhóm N99

## 1. Quy tắc đo cả batch bắt được gì, với ngưỡng nào

Nhóm mở rộng `src/batch_checks.py` với 4 hàm `batch_rule_*` (ngoài 3 quy tắc box `E2`, `E3`, `E6` có sẵn):

1. **`batch_rule_base` (`L-Z` – Sai độ cao cả lô):** Tính theo từng class có `n ≥ 10` (và `≥ 8` box đo được `ctx.ground_z`). Cảnh báo khi đồng thời `|median(base) − REF_BASE| > 0,35 m` **và** `|median(base − ground_z)| > 0,35 m`.
   - **Kết quả bắt được:** **`lo6`** (`Car`: `median_base = −1,230 m`, `base − ground = +0,518 m`, `E2 = 77,8%`; `Cyclist`: `median_base = −0,890 m`, `base − ground = +0,555 m`, `E2 = 71,4%`).
2. **`batch_rule_size` (`L-SIZE` – Sai kích thước cả class):** Tính theo từng class có `n ≥ 15`. Cảnh báo khi `inside_4_3 < 0,20` **và** (`e3_rate ≥ 0,25` hoặc có `≥ 2` chiều trong trung vị `(l, w, h)` rơi ngoài Bảng 4.3).
   - **Kết quả bắt được:** **`lo4`** (`Car`, `n = 135`: trung vị `[3,540; 1,486; 1,274] m` đều dưới cận dưới Bảng 4.3 `[3,8; 1,7; 1,4]`, `inside_4_3 = 0,0%`, `e3_rate = 35,6%`).
3. **`batch_rule_xy` (`L-XY` – Lệch tọa độ mặt bằng):** Tìm phép dịch phẳng `(dx, dy)` tối ưu giúp tăng tỉ lệ điểm LiDAR trên mặt đất (`z > ground_z + 0,25 m`) rơi vào bên trong các box, đồng thời đo độ lệch trung vị giữa tâm đám mây điểm bên trong box và tâm box của `Cyclist` (đối tượng nhỏ, ít bị thiên lệch mặt gần LiDAR). Cảnh báo khi `point_capture_gain ≥ 1,20`, `opt_shift_m ≥ 0,30 m`, và (nếu có `≥ 15` Cyclist) `cyclist_pts_offset_m ≥ 0,15 m`.
   - **Kết quả bắt được:** **`lo1`** (`n = 219`: `point_capture_gain = 1,511`, `opt_fix = (−0,40; +0,35) m`, `opt_shift = 0,532 m`, `cyclist_pts_offset = 0,322 m`, `E6 = 8,2%`).
4. **`batch_rule_yaw` (`L-YAW` – Ngược hướng 180° trên Cyclist):** So sánh góc `yaw` của `Cyclist` (`n ≥ 15`) với `Car` gần nhất trong bán kính 8 m (`ctx.neighbors`), lọc thêm nhóm `Car` song song (`Δyaw < 45°` hoặc `> 135°`, `n_par ≥ 8`) và đối chiếu chiều lưu thông theo làn (`y < −2` đi `+X`, `y > +2` đi `−X`). Cảnh báo khi `opp_par_car_8m ≥ 0,60`, `opp_135_8m ≥ 0,40` và `lane_opp ≥ 0,65`.
   - **Kết quả bắt được:** **`lo3`** (`Cyclist`, `n = 38`: `opp_135_8m = 41,2%` (`7/17`), `opp_par_car_8m = 72,7%` (`8/11`), `lane_opp = 85,7%` (`18/21`)).

Sau khi sửa 4 lô (`lo1`, `lo3`, `lo4`, `lo6`), chạy lại `batch_checks.py --fixed ket-qua` cho thấy **cả 6 lô đều về `L-NONE`** (tổng số cờ từng box giảm từ `516` xuống `391`).

## 2. Cảnh báo nhầm đã thấy (batch nào, vì sao)

- **`lo4` bị cảnh báo phụ `L-XY` ở bản thử đầu (`gain ≥ 1,08`):** Do box `Car` ở `lo4` bị thu nhỏ ~0,85× nên dịch nhẹ box về phía mặt gần cảm biến làm tăng `point_capture_gain = 1,114`, trong khi `Cyclist` không hề lệch (`cyclist_pts_offset = 0,049 m`). Sau khi nâng ngưỡng lên `gain ≥ 1,20` và đối chiếu độ lệch `Cyclist ≥ 0,15 m`, cảnh báo nhầm này được loại bỏ.
- **`lo1` `Cyclist` bị báo nhầm `L-Z` sau khi sửa `L-XY` ở ngưỡng `0,30 m`:** Khi dịch box về đúng vị trí, `median(base − ground_z)` của `Cyclist` ở `lo1` chạm `+0,316 m` do nhiều xe máy chạy sát vỉa hè/địa hình dốc làm `ground_z` (phân vị 5% vòng 4 m) rơi xuống lòng đường thấp hơn, dù đỉnh và đáy đám mây điểm bên trong box khớp hoàn toàn với lô sạch (`top − z98 = +0,152 m`, `base − z02 = −0,120 m`) và `Car` chỉ lệch `+0,089 m`. Nâng ngưỡng `L-Z` lên `0,35 m` loại bỏ lỗi báo nhầm này mà vẫn bắt rất rõ `lo6` (`+0,518 m` và `+0,555 m`).
- **`lo5` `Pedestrian` (`n = 10`):** Có `median(base − ground_z) = +0,494 m` do cỡ mẫu nhỏ và người đi bộ đứng trên vỉa hè cao hơn mặt đường, nhưng `median(base) = −1,333 m` chỉ lệch `REF_BASE (−1,46 m)` có `0,127 m`. Điều kiện kép (lệch cả `REF_BASE` và `ground_z` > `0,35 m`) đã tránh báo nhầm `lo5`.
- **`lo2` `Car` không có `pp_score` và có độ lệch tâm điểm theo trục dọc `du = −0,555 m`:** Do LiDAR chỉ quét được mặt xe hướng về cảm biến, không phải lỗi `L-XY` (`point_capture_gain = 1,001`).

## 3. Thứ script không bắt được và cách nhóm bù bằng cách mở box

- **Xác nhận tuyệt đối hướng đầu–đuôi 180° (`L-YAW` / `E1`):** Quy tắc so với `Car` lân cận chỉ là dấu hiệu thống kê (có thể nhiễu ở ngã tư hoặc đường hai chiều hẹp). Nhóm bù bằng cách mở box trong CVAT kèm **7 ảnh camera** (ít nhất 3 box ở Vòng 2 và 2–3 box khác ở Vòng 3) để nhìn trực tiếp đầu xe máy/xe đạp.
- **Lỗi thiếu box (`E5`), sai class (`E4`) và gán sai trạng thái bị che (`E8`):** Script chỉ kiểm tra trên các box đã xuất hiện trong `prelabel.json`, không thể tự phát hiện vật thể bị model bỏ sót. Nhóm bù bằng cách kiểm tra khung cảnh quanh các box đã mở ở T4 và chấm 60 box QC ngẫu nhiên ở T6.
- **Kiểm chứng quy tắc viết với hỗ trợ AI:** Toàn bộ 4 hàm `batch_rule_*` đều được kiểm định bằng 17/17 unit test (`tests/test_tools.py`, `tests/test_day25_release.py`, `tests/test_final_submission.py`), chạy đối chứng trước/sau khi sửa 4 lô, và kiểm tra chéo với các lô sạch (`lo2`, `lo5`) để đảm bảo 0 báo nhầm.
