# Pre-label có tiết kiệm công không · Nhóm T045

> **[Cần nhóm điền bổ sung số liệu T1 Day 24 trước khi commit `lock-d25`]:** Thư mục `local/` trên repo hiện chưa có file `local/t1_pre.csv`, `local/t1_final.csv` và `local/day24_v1.csv` từ bài Day 24. Vui lòng chạy lại 3 lệnh `prelabel.py cost` bên dưới trên frame Day 24 của nhóm và thay thế các ô `[Điền từ lệnh cost]` trong bảng dưới.

Frame Day 24 đã đo: `[sSSfII — điền mã frame Day 24 của nhóm]` · bản CSV sau khi sửa: `local/t1_final.csv` · lệnh: `python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame <sSSfII>`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (`0,3·xóa + 1·thêm + 0,5·sửa`) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa (`local/t1_pre.csv` → `local/t1_final.csv`) | `[Điền]` | `[Điền]` | `[Điền]` | `[Điền]` | `[Điền]` |
| pre-label → Day 24 v1 (`local/t1_pre.csv` → `local/day24_v1.csv`) | `[Điền]` | `[Điền]` | `[Điền]` | `[Điền]` | `[Điền]` |
| bản bạn sửa → Day 24 v1 (`local/t1_final.csv` → `local/day24_v1.csv`) | `[Điền]` | `[Điền]` | `[Điền]` | `[Điền]` | `[Điền]` |

Vẽ mới toàn bộ tốn `1 × số box`. Sửa pre-label tiết kiệm được: `[Điền % tiết kiệm = 1 − công_sửa / tổng_box_cuối từ lệnh prelabel.py cost]`. *(Tham chiếu trên mẫu đối chứng nội bộ `lo5` sạch `L-NONE` sau khi lọc 44 box ma trên 182 box: giữ `138`, xóa `44`, công sửa `0,3 × 44 = 13,2` so với vẽ mới `138`, tiết kiệm `90,4 %` công với các class model nhận diện tốt như Car/Cyclist gần; tuy nhiên nếu thiếu Bus/Truck phải vẽ mới `1,0/box` thì mức tiết kiệm giảm đi tương ứng.)*

Một lỗi `checks.py` bắt được: `E2` (đáy box lệch mặt đất `> 0,3 m`) và `E6` (box chứa `< 5` điểm LiDAR, như các box ma trên mặt đường trống) · Một lỗi nó bỏ sót: `E5` (bỏ sót hoàn toàn xe có thật như `Bus`/`Truck` ở tầm gần) và `E1` (ngược hướng đầu–đuôi xe khi chỉ dựa vào point cloud mà không xem ảnh camera).

## 3 box tôi tin

*(Ví dụ kiểm chứng từ dữ liệu pre-label của nhóm trên `lo5`, đã mở xác minh ở [audit_log.csv](audit_log.csv) — nhóm có thể thay bằng 3 box trên frame Day 24 nếu muốn)*

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| `s01f18` (`lo5`) | `p4` (`pp_id=578`) | Car | `0,95` | Khoảng cách gần `11,1 m`, kích thước `4,42 × 1,78 × 1,44 m` nằm gọn trong Bảng 4.3, `970` điểm LiDAR bám sát vỏ xe, đáy lệch mặt đất chỉ `+0,14 m` |
| `s02f33` (`lo5`) | `p5` (`pp_id=264`) | Car | `0,93` | Khoảng cách `19,4 m`, kích thước `4,50 × 1,89 × 1,48 m` đạt Bảng 4.3, `330` điểm LiDAR rõ viền chữ L, đáy lệch mặt đất `+0,11 m` |
| `s04f13` (`lo5`) | `p10` (`pp_id=498`) | Car | `(trống)` | Khoảng cách `11,7 m`, kích thước `4,68 × 1,86 × 1,63 m` đạt Bảng 4.3, kiểm trực tiếp trên CVAT thấy khớp sát viền chữ L LiDAR, hướng đúng `357,8°` |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| `s02f33` (`lo5`) | `p2` (`pp_id=166`) | Car | `0,22` | Điểm tin cậy rất thấp (`0,22`), nằm chéo giữa mặt đường trống (`18,0 m`), chỉ có `1` điểm LiDAR và camera không có xe (`E6`) |
| `s01f18` (`lo5`) | `p21` (`pp_id=487`) | Pedestrian | `0,22` | Điểm tin cậy thấp (`0,22`), kích thước `1,17 × 0,87 × 1,86 m` vượt trần dài Bảng 4.3 (`0,90 m`), gán nhầm lên gốc/bụi cây dải phân cách (`E6`) |
| `s04f58` (`lo5`) | `p12` (`pp_id=289`) | Car | `0,19` | Điểm tin cậy thấp nhất nhóm (`0,19`), khoảng cách `21,1 m` nhưng chỉ có `1` điểm LiDAR bên trong box (`E6`) |

Tôi tin model ở class **`Car` trong bán kính `< 25 m`, không bị che khuất, có `pp_score ≥ 0,60` và mật độ điểm LiDAR dày** vì kích thước nằm ổn định trong Bảng 4.3, bám sát viền chữ L và đáy sát mặt đường; ngược lại **không tin** ở các box `pp_score < 0,30`, `Pedestrian` gần bụi cây/cột, và các phương tiện cỡ lớn (`Bus`/`Truck`) do model bỏ sót hoàn toàn trên 5/6 lô.
