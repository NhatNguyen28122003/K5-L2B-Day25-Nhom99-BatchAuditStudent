# Pre-label có tiết kiệm công không · Nhóm N99

Frame Day 24 đã đo: `s05f32` (thuộc phần L5 Day 24 của nhóm, **không** nằm trong 6 lô Day 25 nên không tốn ngân sách 40 lượt) · pre-label Day 14 `best_config.json`: `local/t1_pre.csv` (34 box) · bản sau lọc/sửa CVAT Day 14: `local/t1_final.csv` (30 box) · bản rà Day 24 L5 r0: `local/day24_r0.csv` (18 box; hồ sơ Day 24 của nhóm chưa lưu snapshot `v1` nên đối chiếu bằng bản `r0` đã rà camera ở L5) · lệnh: `python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame s05f32`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
| --- | ---: | ---: | ---: | ---: | ---: |
| pre-label (`t1_pre`) → bản đã sửa (`t1_final`) | 30 | 0 | 4 | 0 | 1,2 |
| pre-label (`t1_pre`) → Day 24 L5 r0 (`day24_r0`) | 18 | 0 | 16 | 0 | 4,8 |
| bản đã sửa (`t1_final`) → Day 24 L5 r0 (`day24_r0`) | 18 | 0 | 12 | 0 | 3,6 |

Vẽ mới toàn bộ tốn `1 × số box` (`30,0` công với 30 box ở `t1_final`, hoặc `18,0` công với 18 box ở `day24_r0`). Sửa pre-label tiết kiệm được: **`96,0%`** (`(30 − 1,2) / 30`) so với `t1_final` (và **`73,3%`** so với ngưỡng lọc chặt hơn ở `day24_r0`), vì các box `Car` khớp tốt không phải vẽ lại từ đầu và xóa box ma chỉ tốn `0,3`/box.

Một lỗi `checks.py` Day 24 bắt được: đáy box lệch mặt đất `> 0,3 m` (`R_DAY` / `E2`, ví dụ `s05f32:p6` đáy cao `+0,58 m`) và box tràn điểm/ngược hướng nghi ngờ (`R_TRAN_DIEM`, `R_LECH_TRUC`, `R_NGUOC_DAU`, bắt được các box ma `p12`, `p17`, `p18` trên `s05f32`). · Một lỗi nó bỏ sót: vật thể có thật bị model bỏ sót hoàn toàn (`E5`, như xe tải ở `s04f37` hay xe buýt ở `s01f19` của Day 24) và không tự phân biệt được cờ ngược đầu thật với cờ nhầm khi chưa xem ảnh camera.

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
| --- | --- | --- | ---: | --- |
| s05f32 | p1 | Car | 0,9472 | Cự ly rất gần (`6,7 m`), kích thước `4,51 × 1,70 × 1,43 m` nằm trong Bảng 4.3, đáy `−1,52 m` sát mặt đường, không bị cờ `checks.py` |
| s05f32 | p2 | Car | 0,9465 | Cự ly gần (`10,4 m`), kích thước `4,51 × 1,72 × 1,46 m` nằm trong Bảng 4.3, đáy `−1,67 m` sát chuẩn VF (`−1,74 m`), không bị cờ `checks.py` |
| s05f32 | p3 | Car | 0,9436 | Cự ly gần (`12,8 m`), kích thước `4,57 × 1,75 × 1,45 m` nằm trong Bảng 4.3, đáy `−1,62 m` ổn định, không bị cờ `checks.py` |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
| --- | --- | --- | ---: | --- |
| s05f32 | p12 | Car | 0,6301 | Cự ly `22,1 m`, bị `checks.py` Day 24 gắn 2 cờ `R_DAY` và `R_LECH_TRUC` (đáy `−1,27 m`); kiểm tra camera ở Day 24 (`#3326`) xác nhận box ma (`E6`) trùm trạm chờ có kính và chậu cây |
| s05f32 | p17 | Cyclist | 0,5124 | Cự ly `25,6 m`, bị `checks.py` Day 24 gắn cờ `R_TRAN_DIEM` (đáy `−2,22 m`); kiểm tra camera ở Day 24 (`#3331`) xác nhận box ma (`E6`) trùm bụi cây tối, không có xe đạp |
| s05f32 | p18 | Car | 0,5044 | Cự ly `17,3 m`, bị `checks.py` Day 24 gắn 2 cờ `R_NGUOC_DAU` và `R_TRAN_DIEM` (đáy `−2,03 m`); kiểm tra camera ở Day 24 (`#3332`) xác nhận box ma (`E6`) trùm hàng cây |

Tôi tin model ở **class `Car` cự ly gần (`< 20 m`), `pp_score ≥ 0,85` và không bị cờ `checks.py`**, vì trên `s05f32` nhóm `Car` cự ly gần đều giữ nguyên đúng kích thước Bảng 4.3 và sát mặt đường. Ngược lại, không tin mặc định ở các box `pp_score < 0,65`, `Cyclist`/`Pedestrian` sát lề cây cối và vật ở xa `> 30 m` vì dễ sinh box ma (`E6`) hoặc lệch độ cao (`E2`).
