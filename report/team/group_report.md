# Báo cáo nhóm · Day 25

- **Mã nhóm và level:** Nhóm N99 · K5-L2B
- **Phân công:** Xem chi tiết vai trò `P1`–`P5`, MSSV và lịch xoay 3 vòng tại [TEAM.md](../../TEAM.md).
- **Thành viên:** Nguyễn Văn Nhất (`P1` · `2A202603273`), Nguyễn Ngọc Đồng (`P2` · `2A202603291`), Trần Đức Kỳ (`P3` · `2A202603277`), Đặng Thu Thúy (`P4` · `2A202603263`), Nguyễn Quốc Hưng (`P5` · `2A202603324`).

## Bảng tổng hợp 6 batch

| Batch | Chẩn đoán ban đầu | Phép sửa giữ lại (`scripts/fix_lot.py`) | Kết quả sau sửa (`batch_report_sau_sua.json`) | Kết quả QC (`qc.csv`, `seed="N99"`) | Quyết định | Nguyên nhân gốc |
| --- | --- | --- | --- | --- | --- | --- |
| lo1 | `L-XY` (toàn lô, 220 box) | `--dx -0.38 --dy 0.38` | Hết cờ (`L-NONE`); `gain` `1,511 → 1,004`, `cyc_offset` `0,322 → 0,011 m`, `E6` `18 → 5` | 11 box: 0 `nang`, 2 `chinh` lẻ (`18,2%`) | **Release** | quy trình |
| lo2 | `L-NONE` (lô sạch, 114 box trong 50 m) | Không sửa (giữ bản gốc) | `L-NONE` (`Car 4,39×1,83×1,56 m`, `base −1,75 m`) | 10 box: 0 `nang`, 0 `chinh` (`0,0%`) | **Release** | model |
| lo3 | `L-YAW` (`Cyclist`, 38 box) | `--class Cyclist --dyaw 3.1416` | Hết cờ (`L-NONE`); `opp_par_car_8m` `72,7% → 27,3%`, `lane_opp` `85,7% → 14,3%`; xác minh `cam01`/`cam06`/`cam08` | 9 box: 0 `nang`, 1 `chinh` lẻ (`11,1%`) | **Release** | model |
| lo4 | `L-SIZE` (`Car`, 135 box) | `--class Car --scale-l 1.17 --scale-w 1.17 --scale-h 1.17 --keep-base` | Hết cờ (`L-NONE`); `med_lwh` `(3,54;1,49;1,27) → (4,14;1,74;1,49) m`, `in4.3` `0% → 60,7%`, `Car E3` `48 → 1` | 10 box: 0 `nang`, 0 `chinh` (`0,0%`) | **Release** | quy trình |
| lo5 | `L-NONE` (lô sạch, 182 box) | Không sửa (giữ bản gốc) | `L-NONE` (`Car 4,12×1,74×1,50 m`, `in4.3 = 69%`) | 9 box: 0 `nang`, 2 `chinh` lẻ `E6` (`22,2%`) | **Release** | model |
| lo6 | `L-Z` (toàn lô, 192 box) | `--dz -0.44` | Hết cờ (`L-NONE`); `med_base_car` `−1,23 → −1,67 m`, `base − g` `+0,518 → +0,078 m`, `E2` `135 → 71` | 11 box: 0 `nang`, 1 `chinh` lẻ (`9,1%`) | **Release** | cảm biến |

## Dẫn chứng bài nộp

Toàn bộ bằng chứng đặt trong [thư mục bài nộp](../../ket-qua/):
- Đo mốc đối chiếu T1 (`s05f32` Day 24, tiết kiệm `96,0%` công sửa): [prelabel_report.md](../../ket-qua/prelabel_report.md)
- Kế hoạch kiểm định & ngân sách: [audit_plan.md](../../ket-qua/audit_plan.md)
- Script và kết quả quét: [src/batch_checks.py](../../src/batch_checks.py), [batch_report.json](../../ket-qua/batch_report.json), [flags.csv](../../ket-qua/flags.csv), [script_note.md](../../ket-qua/script_note.md)
- Nhật ký soi & sửa: [audit_log.csv](../../ket-qua/audit_log.csv) (`35/40` lượt `opened=Y`, dư `5` lượt), [fix_log.csv](../../ket-qua/fix_log.csv), [batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json), cùng 4 tệp đã sửa `lo1_fixed.json`, `lo3_fixed.json`, `lo4_fixed.json`, `lo6_fixed.json`
- Báo cáo lỗi model (đối chiếu 3 điểm yếu Day 24 của nhóm) & 5 phiếu lỗi: [model_defect_report.md](../../ket-qua/model_defect_report.md), [TK-1.md](../../ket-qua/tickets/TK-1.md) – [TK-5.md](../../ket-qua/tickets/TK-5.md)
- QC & Quyết định: [qc.csv](../../ket-qua/qc.csv) (`60` box, `seed="N99"`), [decision.md](../../ket-qua/decision.md), [diagnosis.json](../../ket-qua/diagnosis.json)
- Slide phản biện: [present.pdf](../../ket-qua/present.pdf)

## Kết luận sau phản biện và điều nhóm bỏ sót

- **Giữ hay đổi quyết định:** Nhóm giữ nguyên quyết định `Release` cho cả 6 lô dựa trên bằng chứng định lượng trước/sau sửa (`4/4` lô lỗi hết cờ ở `batch_report_sau_sua.json`, xác minh camera `cam01`/`cam06`/`cam08` ở `lo3`) và `60` box QC (`0` lỗi `nang`, tỉ lệ lặp lỗi `chinh` cao nhất `2/9 = 22,2% ≤ 30%`). Không cần tạo `verdict_revised.json`.
- **Điều nhóm bỏ sót / giới hạn phạm vi:** (1) `31` box nằm ngoài bán kính 50 m ở `lo2` không thuộc phạm vi đánh giá `MAX_RANGE = 50 m`; (2) Chưa quét hết lỗi bỏ sót vật thể (`E5`) và gán sai trạng thái bị che (`E8`) trên toàn bộ 36 frame vì script chỉ đọc box có sẵn và ngân sách soi giới hạn `40` lượt (`35` lượt đã dùng); (3) Cỡ mẫu class hiếm `Bus` (`n = 2`) và `Truck` (`n = 8`) ở `lo2` quá nhỏ để chạy kiểm định thống kê cấp lô.
