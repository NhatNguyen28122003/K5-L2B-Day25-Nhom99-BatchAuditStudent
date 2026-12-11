# Quyết định cho 6 batch · Nhóm N99

Seed QC: `random.seed("N99")` · lệnh: `python scripts/qc_sample.py draw data --group N99 --fixed ket-qua --out ket-qua/qc.csv` · số box: 60 (mỗi lô 9–11 box, đều `≥ 8` box trong bán kính 50 m).

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
| --- | --- | --- | ---: | ---: | --- | --- |
| lo1 | **Release** | `L-XY` (đã sửa) | 2/11 | 0/11 | quy trình | Sau `--dx -0.38 --dy 0.38`: `point_capture_gain` `1,511 → 1,004`, `cyclist_pts_offset` `0,322 → 0,011 m`, `E6` `18 → 5`; QC `18,2%` lỗi lẻ phân tán (`E1 1/11`, `E2 1/11`), hết cờ lô |
| lo2 | **Release** | `L-NONE` | 0/10 | 0/10 | model | Lô sạch (không `pp_score`, có `Truck`/`Bus`, `Car 4,39×1,83×1,56 m`, `base −1,75 m`); `batch_report.json` = `L-NONE`; QC `0/10` lỗi chính |
| lo3 | **Release** | `L-YAW` (đã sửa) | 1/9 | 0/9 | model | Sau `--class Cyclist --dyaw 3.1416`: `opp_par_car_8m` `72,7% → 27,3%`, `lane_opp` `85,7% → 14,3%`; QC `1/9` lỗi lẻ (`E2 1/9`), hết cờ lô |
| lo4 | **Release** | `L-SIZE` (đã sửa) | 0/10 | 0/10 | quy trình | Sau `--class Car --scale-l/w/h 1.17 --keep-base`: `med_lwh` `(3,54;1,49;1,27) → (4,14;1,74;1,49) m`, `in4.3` `0,0% → 60,7%`, `Car E3` `48 → 1` (toàn lô `49 → 2`); QC `0/10` lỗi chính |
| lo5 | **Release** | `L-NONE` | 2/9 | 0/9 | model | Lô PointPillars sạch (`Car 4,12×1,74×1,50 m`, `in4.3 = 69%`); `batch_report.json` = `L-NONE`; QC chỉ có `2/9` lỗi lẻ `E6` cự ly xa (`22,2% ≤ 30%`), đã ghi `TK-5` |
| lo6 | **Release** | `L-Z` (đã sửa) | 1/11 | 0/11 | cảm biến | Sau `--dz -0.44`: `med_base_car` `−1,23 → −1,67 m` (`base − ground` `+0,518 → +0,078 m`), `E2` `135 → 71`; QC `1/11` lỗi lẻ (`E2 1/11`), hết cờ lô |

Luật quyết định nhóm dùng: **Giữ nguyên luật trong README và `scripts/qc_sample.py`**, áp dụng lên **tệp cuối sau khi sửa** (`final_file`):
1. Hoàn tác nếu phép sửa làm chỉ số tệ hơn (không có lô nào phải hoàn tác).
2. Chọn **Hold** nếu lô có `< 8` box đủ điều kiện QC hoặc bằng chứng mơ hồ (cả 6 lô đều có `114–220` box đủ điều kiện và rút được `9–11` box QC/lô).
3. Chọn **Rework** nếu `batch_report_sau_sua.json` vẫn còn cờ `L-*` hoặc QC xuất hiện cùng một mã lỗi chính lặp trên `> 30%` mẫu của lô (không lô nào vi phạm; mức lặp cao nhất chỉ là `2/9 = 22,2%` lỗi lẻ `E6` ở `lo5`).
4. Chọn **Release** cho toàn bộ 6 lô vì cả 4 lô bị cài lỗi (`lo1`, `lo3`, `lo4`, `lo6`) đã được sửa triệt để và 2 lô gốc sạch (`lo2`, `lo5`) không có lỗi cả lô; các lỗi lẻ tự nhiên của model được ghi nhận vào báo cáo và 5 phiếu lỗi `TK-1`–`TK-5`.
