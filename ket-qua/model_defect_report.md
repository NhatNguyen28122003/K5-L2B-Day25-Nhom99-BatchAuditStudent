# Báo cáo lỗi model · Nhóm N99

## 1. Tóm tắt

Trong 6 lô pre-label 3D (`1 092` box tổng, `1 060` box trong bán kính 50 m), nhóm phát hiện **4 lô mắc lỗi cả lô** rõ rệt: `lo1` bị lệch vị trí mặt bằng (`L-XY`, dịch `≈ (+0,38; −0,38) m` toàn lô), `lo3` bị đảo ngược hướng `180°` toàn bộ `Cyclist` (`L-YAW`), `lo4` bị thu nhỏ kích thước toàn bộ `Car` hệ số `≈ 0,85×` (`L-SIZE`, 0% nằm trong Bảng 4.3), và `lo6` bị nâng cao toàn lô `≈ +0,44 m` so với mặt đường (`L-Z`). Hai lô còn lại (`lo2` và `lo5`) không có lỗi cả lô (`L-NONE`), chỉ tồn tại các lỗi lẻ tự nhiên của model. Cả 4 lô lỗi đã được sửa hàng loạt bằng `scripts/fix_lot.py`, kéo số cờ toàn bộ xuống từ `516` còn `391`, xóa sạch 4/4 cảnh báo lô ở `batch_report_sau_sua.json`, và đạt QC trên 60 box mẫu (`Release` cả 6 lô).

## 2. Lỗi theo class × khoảng cách × batch

Số liệu dạng `số box bị cờ (E2/E3/E6) / tổng số box trong bán kính 50 m`, trích xuất từ `ket-qua/flags.csv` và `src/batch_checks.py` trên dữ liệu pre-label gốc:

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
| --- | --- | ---: | ---: | ---: | --- |
| lo1 | Car | 10/29 | 22/55 | 24/57 | `flags.csv`, `batch_report.json` |
| lo1 | Cyclist | 7/9 | 23/35 | 8/25 | `flags.csv`, `batch_report.json` |
| lo1 | Pedestrian | 0/1 | 2/3 | 4/5 | `flags.csv`, `batch_report.json` |
| lo2 | Car | 1/17 | 3/17 | 4/27 | `flags.csv` |
| lo2 | Cyclist | 0/3 | 5/16 | 4/11 | `flags.csv` |
| lo2 | Pedestrian | 1/3 | 0/5 | 1/5 | `flags.csv` |
| lo2 | Truck | 0/3 | 1/3 | 0/2 | `flags.csv` |
| lo2 | Bus | - | - | 1/2 | `flags.csv` |
| lo3 | Car | 4/31 | 6/43 | 23/64 | `flags.csv` |
| lo3 | Cyclist | 4/9 | 5/15 | 6/14 | `flags.csv`, `batch_report.json` (`L-YAW`) |
| lo3 | Pedestrian | - | 1/3 | 2/4 | `flags.csv` |
| lo4 | Car | 17/28 | 24/51 | 24/56 | `flags.csv`, `batch_report.json` (`L-SIZE`) |
| lo4 | Cyclist | 3/4 | 10/16 | 1/10 | `flags.csv` |
| lo4 | Pedestrian | - | 0/2 | 2/3 | `flags.csv` |
| lo5 | Car | 8/29 | 17/36 | 16/58 | `flags.csv` |
| lo5 | Cyclist | 3/4 | 9/24 | 6/21 | `flags.csv` |
| lo5 | Pedestrian | 2/2 | 3/6 | 2/2 | `flags.csv` |
| lo6 | Car | 29/32 | 32/51 | 32/45 | `flags.csv`, `batch_report.json` (`L-Z`) |
| lo6 | Cyclist | 9/9 | 25/31 | 6/19 | `flags.csv`, `batch_report.json` (`L-Z`) |
| lo6 | Pedestrian | - | 2/3 | 2/2 | `flags.csv`, `batch_report.json` (`L-Z`) |

**Xu hướng nổi bật theo khoảng cách:**
- Ở các lô sạch (`lo2`, `lo5`, và `Car` của `lo3`), tỉ lệ cảnh báo tăng rõ ở vùng `30–50 m` (ví dụ `lo3 Car`: `12,9%` ở `< 15 m` tăng lên `35,9%` ở `30–50 m`) do mật độ tia LiDAR thưa dần, dễ xuất hiện `E6` (box ít điểm/box ma) và `E2` (lệch cao độ mặt đất).
- Ở các lô bị lỗi cả lô (`lo4 Car`, `lo6` toàn lô), tỉ lệ cờ tăng vọt ngay cả ở cự ly gần `< 15 m` (`lo6 Car`: `29/32 = 90,6%`; `lo4 Car`: `17/28 = 60,7%`), là dấu hiệu đặc trưng để phân biệt lỗi hệ thống cả lô với suy giảm tự nhiên của model theo khoảng cách.

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
| --- | --- | --- |
| lo1 | `quy trình` | Toàn bộ 6 frame và cả 3 class (`Car`, `Cyclist`, `Pedestrian`) đều dịch phẳng đồng nhất `(+0,38; −0,38) m` so với đám mây điểm LiDAR (`point_capture_gain = 1,511`, `cyclist_pts_offset = 0,322 m`) — điển hình cho lỗi biến đổi/xuất tọa độ trong pipeline tạo lô. |
| lo2 | `model` (không có lỗi cả lô) | Không vượt ngưỡng `L-*`, kích thước `Car` sát chuẩn VF (`4,39 × 1,83 × 1,56 m`), không có `pp_score` và có thêm `Truck`/`Bus`, chỉ còn lỗi lẻ rải rác. |
| lo3 | `model` | Chỉ riêng class `Cyclist` (`n = 38`) bị đảo ngược đầu–đuôi `180°` (`opp_par_car_8m = 72,7%`, `lane_opp = 85,7%`), trong khi `Car` (`n = 138`) cùng lô vẫn đúng chiều lưu thông (`24/30` làn phải hướng `+X`) — đặc trưng cho sai quy ước góc heading của đầu ra model cho class `Cyclist`. |
| lo4 | `quy trình` | Riêng class `Car` (`n = 135`) bị nhân đồng đều hệ số `~0,85×` trên cả 3 trục `(l, w, h)` trong khi đáy box vẫn bám sát mặt đường (`base − ground = +0,091 m`), còn `Cyclist` (`in4.3 = 96,7%`) bình thường — dấu hiệu lỗi hậu xử lý/scale anchor theo class. |
| lo5 | `model` (không có lỗi cả lô) | Các chỉ số toàn lô nằm trong vùng an toàn; chỉ có lỗi lẻ của model (`E6` `10` box xa, `Pedestrian` trên vỉa hè lệch `ground_z`). |
| lo6 | `cảm biến` | Toàn bộ 3 class trên cả 6 frame đều lơ lửng cao hơn mặt đất một hằng số `~+0,44 m` (`Car`: `+0,518 m`, `Cyclist`: `+0,555 m`, `Pedestrian`: `+0,873 m`, tổng `135` cờ `E2`) — điển hình cho lệch hiệu chuẩn độ cao gắn cảm biến LiDAR (extrinsic `z`). |

## 4. So với Day 24

Đối chiếu trực tiếp với các điểm yếu đã ghi nhận trên 30 frame Day 24 của Nhóm 99 (`L1`–`L5`, `408` hộp pre-label, `checks.py` bắt `139` cờ ở bản cuối / `190` cờ ở bản `r0`):
1. **Điểm yếu #1 ở Day 24 — Lỗi độ cao đáy hộp (`E2` / `R_DAY` chiếm `93/139` cờ, nổi bật ở `L1: 21/65` như `s02f11 #3010` cao `+0,48–0,59 m`, `#3018` `+0,66 m` và `L5: 23/100` như `s05f32 #3320` `+0,58 m`):** Ở Day 24, `E2` xuất hiện rải rác với dấu hỗn hợp (hộp cao, hộp chìm) nên phải soi Side view và chỉnh từng hộp; còn ở Day 25, lỗi độ cao tại `lo6` mang tính hệ thống đồng loạt (`+0,518 m` ở `Car`, `+0,555 m` ở `Cyclist`) nên hạ một lần bằng `--dz -0.44` đã giải quyết cả `192` box. Ngược lại, `E2` rải rác trên `Pedestrian` vỉa hè (`lo5`, `7/10` box) vẫn là cùng kiểu nhiễu địa hình như Day 24.
2. **Điểm yếu #2 ở Day 24 — Hộp ma/tràn điểm (`E6` / `R_TRAN_DIEM`: `42/139` cờ) và bỏ sót vật thật (`E5`):** Ở Day 24, rà camera ở `L4` thấy `6/13` lỗi thật là `E6` hộp trùm cây/rào chắn (`s04f02 #3258`, `s05f48 #3291–3294`), `L5` có `13/30` lỗi là `E6` trùm cột/bụi cây (`s01f24 #3350`, `s05f32 #3318, #3326, #3331, #3332`), kèm các ca `E5` nặng như xe tải xanh ở `s04f37`, xe buýt ở `s01f19` và `s02f00`. Ở Day 25, lỗi lẻ `E6` vẫn lặp lại ở vùng xa `30–50 m` (`29` cờ `E6` sau sửa, riêng `lo5` có `10/182` box, ghi ở `TK-5`) và script trên JSON tiếp tục không tự phát hiện được `E5`.
3. **Điểm yếu #3 ở Day 24 — Lỗi ngược đầu (`E1` / `R_NGUOC_DAU`) và cờ nhầm khi chỉ nhìn hình học:** Ở Day 24, `L2` có `8/96` hộp cờ `R_NGUOC_DAU` (`#3074`, `#3112` ngược thật) nhưng nhiều ca như `s02f11 #3007` (`L1`), `s04f36 #3262` (`L4`), `s02f36 #3394` (`L5`) lại là cờ nhầm và chỉ bác bỏ được bằng ảnh camera. Sang Day 25, điểm mù hướng đầu–đuôi lặp lại ở quy mô cả class `Cyclist` trên `lo3` (`38/38` box ngược `180°`), và nhóm đã áp dụng đúng bài học Day 24: kết hợp thống kê `batch_rule_yaw` với đối chiếu trực tiếp `cam01`/`cam06`/`cam08` trước khi xoay `+π`.
4. **Khác biệt về kích thước (`E3`):** Ngoài lỗi cả class `L-SIZE` trên `lo4`, trên các lô PointPillars sạch (`lo1`, `lo3`, `lo5`, `lo6`), model vẫn dự đoán `Car` hơi nhỏ hơn chuẩn VF (`med l ≈ 4,04 m` so với `4,42 m`, chỉ `53–69%` lọt Bảng 4.3) — đây là đặc trưng chung của model chứ không phải lỗi riêng của một lô.

## 5. Chưa xem

- **Chưa kiểm tra các đối tượng ngoài bán kính 50 m:** Đặc biệt ở `lo2` có `31` box nằm ngoài 50 m (nằm ngoài phạm vi đánh giá `MAX_RANGE = 50 m` của bài lab).
- **Chưa quét toàn diện lỗi bỏ sót vật thể (`E5`) và sai nhãn bị che (`E8`) trên toàn bộ 36 frame:** Do ngân sách mở box giới hạn 40 lượt (`35` lượt đã dùng) và 60 box QC chỉ rút trên các box đã tồn tại trong tệp cuối.
- **Chưa kiểm định thống kê cấp lô cho class hiếm `Bus` (`n = 2`) và `Truck` (`n = 8`) ở `lo2`:** Cỡ mẫu quá nhỏ (`< 10`), nhóm mới chỉ kiểm tra qua các box mẫu ngẫu nhiên trong T4 (`s03f33:p3 Truck`) và T6.
