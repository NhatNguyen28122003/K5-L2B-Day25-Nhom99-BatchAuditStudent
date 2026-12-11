# Báo cáo cá nhân · Đặng Thu Thúy (P4)

- **MSSV:** `2A202603263` (mã số dùng cho `labkit`: `202603263`)
- **Mã vai:** P4 · Phụ trách QC (`qc_sample.py`, `qc.csv` ≥ 60 box, `decision.md`, `diagnosis.json`)
- **Lô phụ trách theo vòng T4:** Vòng 1: `lo5` · Vòng 2: `lo4` (mở 3 `Car` + 1 `Cyclist` xác nhận `L-SIZE` và sửa `--scale-l/w/h 1.17 --keep-base`) · Vòng 3: `lo3` (xác minh 3 `Cyclist` sau sửa trên camera) · T6 QC: `lo4` (10 box), `lo6` (11 box)

## Nhật ký công việc & tự đối chiếu

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (`s05f32`) | Cần tách bạch rành mạch giữa lỗi lẻ của model và lỗi cả lô khi chấm QC | `pred_A → ref_A` trên `s05f32` chỉ xóa 4 box ma (`cost = 1,2`), giữ nguyên 30 box | Áp dụng quy tắc `> 30%` lặp cùng một mã lỗi ở T6 |
| Lô của tôi ở vòng 1 (`lo5`) | `lo5` không có cờ lô (`L-NONE`) | `Car` `4,12×1,74×1,50 m`, `in4.3 = 69%`, `Cyclist` `in4.3 = 94%` | Chuyển `P5` mở kiểm tra xác nhận ngẫu nhiên ở Vòng 2 |
| Lô của tôi ở vòng 2 (`lo4`) | `lo4` bị `L-SIZE` chỉ trên `Car`, đáy giữ sát đất nên sửa kèm `--keep-base` | 3/3 `Car` mở (`s02f06:p26`, `s02f27:p23`, `s03f52:p4`) nhỏ hơn Bảng 4.3 (`3,02–3,25 m`), điểm nóc tràn; `Cyclist` bình thường | Bàn giao `P5` xác minh Vòng 3 |
| Lô của tôi ở vòng 3 (`lo3`) | Xác nhận 3 `Cyclist` mới của `lo3_fixed.json` đều đúng chiều lưu thông trên camera | `s04f59:p1` (`cam06`), `s05f12:p4` (`cam06`), `s03f45:p2` (`cam08`) đều khớp hướng đầu xe (`OK`) | Rút mẫu QC 60 box với `seed="N99"` |
| Một cảnh báo của script mà tôi cho là nhầm | Cờ `E3` rải rác trên `Cyclist` ở `lo2` (`8/30` box thấp hơn 1,4 m một chút) | Trung vị vẫn nằm trong Bảng 4.3 (`1,95×0,78×1,48 m`), không phải lỗi scale cả class | Không sửa `lo2`, giữ `L-NONE` và `Release` |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Ban đầu định scale `lo4` mà không dùng `--keep-base` | Kiểm tra thấy `med_base = −1,70 m` đã sát đất còn `top − z98 = −0,127 m` bị tụt nóc; không `--keep-base` sẽ làm đáy chìm xuống đất | Dùng `--keep-base` để giữ nguyên mặt đáy |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:** Tôi đã đổi cách sửa `lo4` sang bật `--keep-base` sau khi kiểm tra thấy mặt đáy `Car` vốn đã bám đường (`base − g = +0,091 m`); điều còn lưu ý là ở `lo2` cỡ mẫu `Bus` (`2` box) và `Truck` (`8` box) quá nhỏ nên chỉ kiểm tra qua mẫu QC mà chưa đủ mạnh về thống kê.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh:**
   Lỗi một box chỉ xuất hiện cục bộ ở từng đối tượng riêng biệt, trong khi **lỗi cả lô** là sai lệch đồng bộ trên cả một class hoặc toàn lô, vượt ngưỡng thống kê so với Bảng 4.3 / các lô sạch và khắc phục được bằng một phép biến đổi chung. Ví dụ: mã **`L-SIZE`** ở **`lo4`** trên `Car` (`n = 135`) được xác minh bởi trung vị kích thước **`(3,54 × 1,49 × 1,27) m`**, có **`0,0%` (`0/135`)** nằm trong Bảng 4.3 và tỉ lệ cờ `E3` đạt **`35,6%`** (`48/135` box `Car`, so với `0–2%` ở các lô khác).

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác:**
   Giữ phép sửa khi các chỉ số định lượng phục hồi về dải chuẩn, không còn cảnh báo trong `batch_report_sau_sua.json`, và kiểm chứng trên các box mới chưa mở đều đạt; nếu làm chỉ số xấu đi phải hoàn tác. Trên `lo4` sau lệnh `--class Car --scale-l 1.17 --scale-w 1.17 --scale-h 1.17 --keep-base`, tỉ lệ `Car` trong Bảng 4.3 tăng từ **`0,0%` lên `60,7%`**, `Car E3` giảm từ **`48` xuống `1` box** (toàn lô `49 → 2`), trung vị về `(4,14 × 1,74 × 1,49) m` mà `base − ground` vẫn giữ `+0,094 m`. Xác minh bằng cách để `P5` mở 3 box `Car` khác (`s04f07:p1`, `s04f27:p1`, `s05f09:p2`) kiểm tra kích thước bao khít đám mây điểm.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   Chọn quyết định **`Hold`** (giữ nguyên `Hold` đến lúc nộp cuối `submit-d25`), chấm hết cả 7 box trong `ket-qua/qc.csv`, và ghi rõ lý do vào trường **`"qc_shortfall"`** (cùng **`"root_cause"`** hợp lệ) trong **`ket-qua/diagnosis.json`**, đồng thời nêu cụ thể trong `ket-qua/decision.md`.
