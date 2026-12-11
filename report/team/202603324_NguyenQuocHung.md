# Báo cáo cá nhân · Nguyễn Quốc Hưng (P5)

- **MSSV:** `2A202603324` (mã số dùng cho `labkit`: `202603324`)
- **Mã vai:** P5 · Điều phối giờ, đổi vòng T4, kiểm soát tên tệp & bảo mật fork public, chuẩn bị slide `ket-qua/present.pdf`
- **Lô phụ trách theo vòng T4:** Vòng 1: `lo6` · Vòng 2: `lo5` (mở 4 box xác nhận `L-NONE` và ghi lỗi lẻ) · Vòng 3: `lo4` (xác minh 3 `Car` sau sửa) · T6 QC: `lo5` (9 box)

## Nhật ký công việc & tự đối chiếu

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (`s05f32`) | Đo `prelabel.py cost` trên `s05f32` tiết kiệm `96,0%` công sửa; soát quy trình bảo mật fork trước khi push | `labkit` chặn mọi rò rỉ file ảnh/dữ liệu VF lên fork public | Kiểm soát slide `present.pdf` chỉ dùng bảng & biểu đồ |
| Lô của tôi ở vòng 1 (`lo6`) | `lo6` bị `L-Z` toàn lô rõ rệt | `Car base − g = +0,518 m`, `Cyclist +0,555 m`, `135` cờ `E2` | Bàn giao `P1` mở box góc nhìn bên và hạ độ cao ở Vòng 2 |
| Lô của tôi ở vòng 2 (`lo5`) | `lo5` là lô sạch (`L-NONE`), chỉ có lỗi lẻ của model | 2 box `OK` (`s01f18:p4`, `s01f40:p1`), 1 `Pedestrian` trên vỉa hè (`E2` nhẹ), 1 `Car` xa ít điểm (`E6`) | Không sửa hàng loạt, đưa lỗi lẻ vào `TK-5.md` |
| Lô của tôi ở vòng 3 (`lo4`) | Xác nhận `lo4_fixed.json` đã phục hồi kích thước `Car` chính xác | 3 `Car` mới (`s04f07:p1`, `s04f27:p1`, `s05f09:p2`) đều nằm trong Bảng 4.3 và sát đất | Tổng hợp số liệu vào 5 slide `ket-qua/present.pdf` |
| Một cảnh báo của script mà tôi cho là nhầm | Cờ `E6` ở một số box cự ly `35–50 m` dù thực tế là xe thật ít tia LiDAR | Ở cự ly xa, mật độ điểm tự nhiên thưa nên `< 5` điểm chưa chắc là box ma | Kết hợp kiểm tra trên CVAT và không vội xóa hàng loạt |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Từng cân nhắc đánh `Hold` cho `lo5` vì thấy `2/9` box QC dính `E6` | Tỉ lệ `2/9 = 22,2% ≤ 30%`, đều ở cự ly xa và không có cờ `L-*` → lỗi lẻ tự nhiên của model | Giữ quyết định `Release` cho `lo5` theo đúng bảng luật |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:** Tôi đã đổi từ ý định giữ `Hold` cho `lo5` sang `Release` sau khi đối chiếu bảng quyết định (`2/9 = 22,2% ≤ 30%` là lỗi lẻ `E6` của model và đã lập phiếu `TK-5`); điều còn cần theo dõi là các vật thể ngoài `50 m` (`31` box ở `lo2`) chưa nằm trong phạm vi chấm QC.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh:**
   Lỗi một box là sai sót cục bộ trên từng đối tượng đơn lẻ (không thể sửa bằng phép biến đổi chung), còn **lỗi cả lô** là sai lệch hệ thống lặp đồng loạt trên một class hoặc cả lô, tạo độ lệch thống kê rõ rệt so với Bảng 4.3 / mặt đất / các lô sạch. Ví dụ: ở **`lo6`**, mã **`L-Z`** được xác minh qua trung vị `base − ground_z = +0,518 m` ở `Car` (`n = 128`, `E2 = 77,8%`) và `+0,555 m` ở `Cyclist` (`n = 59`, `E2 = 71,4%`).

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác:**
   Chỉ giữ phép sửa khi chỉ số lô trở về ngưỡng sạch (hết cờ ở `batch_report_sau_sua.json`), không phát sinh tác dụng phụ sang trục/class khác, và kiểm chứng trực tiếp trên các box mới đều cải thiện; nếu xấu đi phải hoàn tác. Ví dụ trên `lo4` sau khi phóng to `Car` hệ số `1,17×` kèm `--keep-base`: tỉ lệ `Car` nằm trong Bảng 4.3 tăng từ **`0,0%` lên `60,7%`**, `Car E3` giảm từ **`48` xuống `1`** (toàn lô `49 → 2`), và `E6` giảm từ **`9` xuống `3`**. Xác minh bằng cách mở 3 box `Car` chưa xem ở Vòng 3 (`s04f07:p1`, `s04f27:p1`, `s05f09:p2`) kiểm tra hộp bao khớp điểm LiDAR và mặt đáy không bị chìm.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   Chọn quyết định **`Hold`** (và giữ nguyên `Hold` đến mốc nộp cuối `submit-d25`), chấm hết toàn bộ 7 box trong `ket-qua/qc.csv`, đồng thời ghi rõ lý do thiếu mẫu vào trường **`"qc_shortfall"`** (kèm **`"root_cause"`** hợp lệ) trong **`ket-qua/diagnosis.json`** và mô tả trong `ket-qua/decision.md`.
