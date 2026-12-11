# TK-5 · Lỗi lẻ của PointPillars ở cự ly xa (E6 box ít điểm và E2 cao độ rìa đường)

- **Mã:** TK-5
- **Batch:** lo5
- **Mức:** chinh
- **Trạng thái:** mở
- **Kiểu:** E6
- **Hiện tượng:** Ngay cả trên các lô không có lỗi cả lô (`lo5`) hoặc đã sửa lỗi cả lô (`lo1`, `lo3`, `lo4`, `lo6`), PointPillars vẫn phát sinh rải rác `29` box `< 5` điểm LiDAR (`E6`) sau sửa (`lo1: 5`, `lo2: 1`, `lo3: 4`, `lo4: 3`, `lo5: 10`, `lo6: 6`; riêng `lo5` có `10/182 = 5,5%`) và tỉ lệ cờ `E2` tăng mạnh ở cự ly `30–50 m` cùng nhóm `Pedestrian` trên vỉa hè.
- **Bằng chứng:** `ket-qua/flags.csv` (`lo5`: `10` cờ `E6`, `61` cờ `E2`; `lo5 Pedestrian` `7/10` bị cờ do đứng trên vỉa hè cao hơn mặt đường `base − ground = +0,494 m`); `ket-qua/audit_log.csv` dòng 28–29 (Vòng 2 `P5` kiểm tra `lo5` ghi nhận `E2` và `E6` lẻ); `ket-qua/qc.csv` dòng 47–48 (`lo5` có `2/9` box mẫu dính `E6` ở cự ly xa).
- **Ví dụ:** `lo5` `s05f19:p16` (`Car`, `1` điểm LiDAR ở cự ly xa, ghi trong `audit_log.csv`), `lo5` `s02f33:p4` (`Pedestrian`, dài `1,43 m` vượt Bảng 4.3, `base − g = +0,54 m`), `lo5` `s02f33:p18` (`Pedestrian`, `base = −0,85 m`, `ground = −1,91 m`).
- **Tác động:** Khoảng `2–6%` box ở mỗi lô PointPillars (`30–50 m`), tập trung ở vùng thưa điểm và người đi bộ sát lề đường. Không làm hỏng cả lô nhưng tăng công xóa box ma (`0,3`/box) cho đội gán nhãn.
- **Đề nghị:** Đội model lọc ngưỡng `pp_score` theo khoảng cách (tăng ngưỡng cho vùng `> 30 m` hoặc yêu cầu tối thiểu `≥ 5` điểm LiDAR trong box) và huấn luyện bổ sung dữ liệu `Pedestrian` trên vỉa hè/địa hình dốc.
- **Đã làm:** Không áp dụng phép biến đổi cả lô vì đây là lỗi lẻ phân tán của model (nếu sửa đồng loạt sẽ làm hỏng các box đúng). Đã ghi nhận vào báo cáo lỗi model và giữ quyết định `Release` cho `lo5`.
