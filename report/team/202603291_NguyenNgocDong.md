# Báo cáo cá nhân · Nguyễn Ngọc Đồng (P2)

- **MSSV:** `2A202603291` (mã số dùng cho `labkit`: `202603291`)
- **Mã vai:** P2 · Phụ trách script (`src/batch_checks.py`, `scripts/fix_lot.py`, kiểm định số liệu trước/sau sửa)
- **Lô phụ trách theo vòng T4:** Vòng 1: `lo3` · Vòng 2: `lo1`, `lo2` (mở 4 box `lo1` sửa `--dx -0.38 --dy 0.38`, mở 4 box `lo2` xác nhận `L-NONE`) · Vòng 3: `lo6` (xác minh 3 box sau sửa) · T6 QC: `lo2` (10 box)

## Nhật ký công việc & tự đối chiếu

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (`s05f32`) | `checks.py` Day 24 bắt tốt `R_DAY`/`R_TRAN_DIEM` nhưng không đo được lỗi hệ thống toàn lô | Cần bổ sung 4 quy tắc cấp lô vào `batch_checks.py` | Dùng ngưỡng kiểm chứng chéo trên 6 lô |
| Lô của tôi ở vòng 1 (`lo3`) | `lo3` bị `L-YAW` trên `Cyclist` (`180°`) | `opp_par_car_8m = 72,7%` (`8/11`), `lane_opp = 85,7%` (`18/21`) | Bàn giao `P3` mở ảnh camera xác nhận ở Vòng 2 |
| Lô của tôi ở vòng 2 (`lo1`, `lo2`) | `lo1` bị `L-XY` toàn lô, đã sửa `dx=-0.38, dy=+0.38`; `lo2` sạch `L-NONE` | 4/4 box `lo1` lệch tâm `E7` cùng hướng; 4/4 box `lo2` khớp chuẩn | Chuyển `lo1_fixed.json` sang `P3` xác minh ở Vòng 3 |
| Lô của tôi ở vòng 3 (`lo6`) | Xác nhận phép sửa `--dz -0.44` trên `lo6` đạt yêu cầu | 3 box mới (`s01f56:p3` `930` pts, `s04f47:p5` `1755` pts, `s05f41:p4` `83` pts) đều có `|base − g| ≤ 0,22 m` | Giữ `lo6_fixed.json` để rút mẫu QC |
| Một cảnh báo của script mà tôi cho là nhầm | `lo1` `Cyclist` sau sửa báo `L-Z` khi ngưỡng để `0,30 m` | `base − ground_z = +0,316 m` do độ dốc vỉa hè, trong khi `top − z98 = +0,147 m` hoàn toàn bình thường | Điều chỉnh ngưỡng `L-Z` lên `0,35 m`, kiểm tra lại 17/17 unit test |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Các box `Car` lớn ở `lo1` (`s03f21:p1`, `s03f49:p1`) thoạt nhìn vẫn chứa > 400 điểm LiDAR | Kiểm tra tâm điểm và `Cyclist` cùng lô mới thấy cả 3 class đều dịch phẳng `0,53 m` | Dịch toàn bộ `220` box của `lo1`, không chỉ riêng `Cyclist` |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:** Tôi đã đổi từ ý định chỉ dịch `Cyclist` ở `lo1` sang dịch toàn lô `220` box sau khi kiểm tra 2 `Car` (`s03f21:p1`, `s03f49:p1`) thấy cùng hướng lệch; điều còn cân nhắc là ước lượng `opt_shift` tối ưu `(-0,375; +0,350)` vẫn có biên độ sai số nhỏ `~0,03 m` do LiDAR chỉ quét một mặt của thân xe.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh:**
   Lỗi một box xảy ra riêng lẻ không theo quy luật chung, còn **lỗi cả lô** là độ lệch đồng nhất trên cả một class hoặc toàn lô mà phép thống kê tổng hợp phát hiện được và sửa được bằng một lệnh biến đổi. Ví dụ: mã **`L-XY`** ở **`lo1`** được xác minh qua `point_capture_gain = 1,511` khi dịch toàn bộ `219` box thêm `(−0,40; +0,35) m` (so với `1,001–1,011` ở các lô sạch) và độ lệch trung vị tâm đám mây điểm `Cyclist` là `0,322 m` (`dx = −0,213 m, dy = +0,241 m`).

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác:**
   Chỉ giữ phép sửa khi chỉ số định lượng giảm rõ về mức nền của lô sạch, `batch_report_sau_sua.json` hết cờ `L-*` và mở kiểm chứng trên box mới xác nhận tốt lên; ngược lại phải hoàn tác. Ở `lo1`, sau lệnh `--dx -0.38 --dy 0.38`, `point_capture_gain` giảm từ **`1,511` xuống `1,004`**, độ lệch tâm điểm `Cyclist` giảm từ **`0,322 m` xuống `0,011 m`**, và số cờ `E6` giảm từ **`18` xuống `5`**. Xác minh bằng cách để `P3` mở các box chưa xem ở frame khác (`s05f39:p3`, `s01f29:p1`) kiểm tra điểm LiDAR đã nằm gọn trong box.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   Chọn **`Hold`** (giữ `Hold` cho đến `submit-d25`), chấm hết cả 7 box trong `ket-qua/qc.csv`, đồng thời ghi lý do thiếu mẫu vào trường **`"qc_shortfall"`** (và ghi **`"root_cause"`** hợp lệ) trong **`ket-qua/diagnosis.json`** cũng như giải thích trong `ket-qua/decision.md`.
