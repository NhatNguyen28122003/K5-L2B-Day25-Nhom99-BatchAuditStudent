# TEAM · Day 25

- Mã nhóm: N99
- Lớp: K5-L2B

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV dạng số 9 chữ số vì `labkit` đối chiếu theo biểu thức `[0-9]+` với tên tệp báo cáo cá nhân (mã học viên đầy đủ K5 có tiền tố `2A`: `2A202603273`, `2A202603291`, `2A202603277`, `2A202603263`, `2A202603324`).

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 202603273 | Nguyễn Văn Nhất | P1 | Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc |
| 202603291 | Nguyễn Ngọc Đồng | P2 | Phụ trách script: `batch_checks.py`, `fix_lot.py`, kiểm định số liệu |
| 202603277 | Trần Đức Kỳ | P3 | Phụ trách nhật ký: `audit_log.csv`, `fix_log.csv`, báo cáo lỗi model, phiếu lỗi |
| 202603263 | Đặng Thu Thúy | P4 | Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md`, `diagnosis.json` |
| 202603324 | Nguyễn Quốc Hưng | P5 | Điều phối giờ, đổi vòng T4, kiểm soát tên tệp, `present.pdf` |

## Chia vòng

**Nhóm 5 người**

| Vòng | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | Nguyễn Văn Nhất (P1) |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | Nguyễn Ngọc Đồng (P2) |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | Trần Đức Kỳ (P3) |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | Đặng Thu Thúy (P4) |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide | Nguyễn Quốc Hưng (P5) |

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.
