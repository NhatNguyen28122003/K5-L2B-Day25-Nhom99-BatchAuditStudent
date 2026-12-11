# Báo cáo cá nhân · Nguyễn Văn Nhất (P1)

- **MSSV:** `2A202603273` (mã số dùng cho `labkit`: `202603273`)
- **Mã vai:** P1 · Phụ trách hướng dẫn (kế hoạch `audit_plan.md`, hệ mã lỗi, luật quyết định, nguyên nhân gốc)
- **Lô phụ trách theo vòng T4:** Vòng 1: `lo1`, `lo2` · Vòng 2: `lo6` (mở 4 box xác nhận `L-Z` và sửa `--dz -0.44`) · Vòng 3: `lo5` · T6 QC: `lo1` (11 box)

## Nhật ký công việc & tự đối chiếu

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (`s05f32`) | Pre-label tiết kiệm `96,0%` công sửa (`1,2` so với `30,0`) nhưng vẫn sinh box ma ở bụi cây/hàng rào | `Car` gần `< 15 m` (`p1`–`p3`, `score ≥ 0,94`) khớp chuẩn; 4 box `p23,p24,p26,p32` phải xóa | Soát lỗi hệ thống cả lô trước khi sửa tay từng box |
| Lô của tôi ở vòng 1 (`lo1`, `lo2`) | `lo1` nghi `L-XY` toàn lô; `lo2` sạch (`L-NONE`) | `lo1` `point_capture_gain = 1,511`, `cyc_offset = 0,322 m`; `lo2` không vượt ngưỡng nào | Chuyển `lo1` và `lo2` sang `P2` mở box xác nhận ở Vòng 2 |
| Lô của tôi ở vòng 2 (`lo6`) | Xác nhận `lo6` bị `L-Z` toàn lô (`+0,44 m`), sửa bằng `--dz -0.44` | 4/4 box mở (`s01f43:p10,p7`, `s02f34:p7`, `s03f57:p4`) đều lơ lửng `+0,50` đến `+0,56 m` | Chuyển `lo6_fixed.json` sang `P2` xác minh ở Vòng 3 |
| Lô của tôi ở vòng 3 (`lo5`) | Giữ nguyên `lo5` (`L-NONE`), không sửa cả lô | Không có cờ lô trong `batch_report_sau_sua.json`, chỉ có lỗi lẻ ở xa và vỉa hè | Ghi nhận lỗi lẻ vào `TK-5.md` và chạy QC T6 |
| Một cảnh báo của script mà tôi cho là nhầm | Cảnh báo phụ `L-XY` trên `lo4` ở ngưỡng `gain ≥ 1,08` | `lo4` bị co nhỏ `Car` `0,85×` nên dịch nhẹ tăng điểm, còn `Cyclist` chỉ lệch `0,049 m` | Đã nâng ngưỡng `gain ≥ 1,20` kèm kiểm `Cyclist ≥ 0,15 m` |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Ban đầu cân nhắc chỉ hạ trục `z` riêng cho `Car` ở `lo6` vì nghĩ `Cyclist` (`s01f43:p7`) lệch do vỉa hè | Mở `s01f43:p7` (`151` điểm, `base − g = +0,56 m`) và đối chiếu cả 3 class đều nâng `+0,52–0,87 m` → xác nhận `L-Z` toàn lô | Áp dụng `--dz -0.44` cho toàn bộ 192 box cả 3 class ở `lo6` |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:** Tôi đã đổi phạm vi sửa `lo6` từ chỉ `Car` sang toàn lô `ALL` sau khi mở `s01f43:p7` thấy `Cyclist` cũng lơ lửng `+0,56 m`; điều còn phân vân là các box `E5` bị model bỏ sót hoàn toàn ngoài phạm vi quét JSON vẫn cần một lượt rà toàn frame khi đưa vào tập huấn luyện.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh:**
   Lỗi một box là sai lệch cục bộ, ngẫu nhiên ở từng đối tượng riêng lẻ (ví dụ một xe ở xa bị thiếu điểm `E6`), không lặp theo một quy luật chung nên phải sửa tay từng box. Ngược lại, **lỗi cả lô** là sai lệch mang tính hệ thống lặp cùng một hướng/độ lớn trên hàng chục đến hàng trăm box của cả một class hoặc toàn lô, và có thể khắc phục đồng loạt bằng một phép biến đổi duy nhất. Ví dụ: ở **`lo6`**, mã **`L-Z`** được xác minh bằng trung vị độ cao đáy so với mặt đất `median(base − ground_z) = +0,518 m` trên `128` box `Car` (`median_base = −1,230 m` so với tham chiếu `−1,74 m`, tỉ lệ cờ `E2 = 77,8%`), cao hơn hẳn mức `+0,05` đến `+0,14 m` của các lô sạch.

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác:**
   Giữ phép sửa khi chỉ số mục tiêu cải thiện rõ về vùng bình thường (tệp `batch_report_sau_sua.json` hết cờ `L-*` và không phát sinh cờ phụ mới), đồng thời không làm xấu các chỉ số khác; nếu chỉ số tệ hơn hoặc phát sinh lỗi mới thì hoàn tác ngay. Ví dụ trên `lo6` với `--dz -0.44`: `median(base − ground_z)` của `Car` giảm từ **`+0,518 m` xuống `+0,078 m`** và số cờ `E2` toàn lô giảm từ **`135` xuống `71`**. Cách xác minh là để thành viên khác (Vòng 3) mở kiểm tra **ít nhất 2–3 box khác** (chưa mở ở Vòng 2, ở các frame khác như `s01f56:p3`, `s04f47:p5`, `s05f41:p4`) ở góc nhìn bên để xác nhận đáy box đã bám sát mặt đường.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   Nhóm phải rút và chấm toàn bộ 7 box đó, chọn quyết định **`Hold`** (và giữ nguyên `Hold` đến lúc nộp cuối `submit-d25`), đồng thời điền trường **`"qc_shortfall"`** (ví dụ `"Chỉ còn 7 box trong bán kính 50 m sau sửa"`) cùng **`"root_cause"`** hợp lệ trong **`ket-qua/diagnosis.json`** và giải thích rõ trong `ket-qua/decision.md`.
