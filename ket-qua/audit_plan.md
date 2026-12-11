# Kế hoạch kiểm định · Nhóm T045

> Ghi chú số liệu T2 (từ `python check_setup.py --data data --counts`, 6 frame/lô, tổng 1.086 box):
> - `lo1`: Car 142, Cyclist 69, Pedestrian 9 (tổng 220)
> - `lo2`: Car 82, Cyclist 34, Pedestrian 14, Truck 11, Bus 4 (tổng 145)
> - `lo3`: Car 138, Cyclist 38, Pedestrian 7 (tổng 183)
> - `lo4`: Car 135, Cyclist 30, Pedestrian 5 (tổng 170)
> - `lo5`: Car 123, Cyclist 49, Pedestrian 10 (tổng 182)
> - `lo6`: Car 128, Cyclist 59, Pedestrian 5 (tổng 186)

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (`L-Z` — sai độ cao đáy box hàng loạt):** Ít nhất một lô trong `lo1`–`lo6` (ưu tiên kiểm trên `Car` vì mọi lô đều có ≥ 82 box) có lỗi dịch trục Z hàng loạt khiến đáy box bay hoặc chìm so với mặt đường. **Bác bỏ nếu** trên mọi lô và mọi class có `n ≥ 5`, `|median(z − h/2) − REF_BASE| ≤ 0,25 m` **và** `|median((z − h/2) − ground_z)| ≤ 0,25 m`.
- **H2 (`L-SIZE` — sai kích thước hàng loạt):** Một hoặc nhiều lô có lỗi co giãn hoặc lệch kích thước `l/w/h` cả lô (đặc biệt lưu ý `lo2` vì là lô duy nhất có `Bus` = 4, `Truck` = 11 và ít `Car` hơn hẳn các lô khác: 82 so với 123–142; riêng `Bus` chỉ có 4 box nên không đủ `n ≥ 5` để kết luận theo trung vị). **Bác bỏ nếu** ở mọi lô và mọi class có `n ≥ 5`, trung vị dài/rộng/cao nằm trong Bảng 4.3, trung vị `Car` lệch ≤ 10% so với `4,42 × 1,80 × 1,55 m`, và tỉ lệ box bị cảnh báo `E3` ≤ 10%.
- **H3 (`L-XY` — lệch vị trí trên mặt bằng):** Ít nhất một lô bị dịch tâm box theo trục X hoặc Y so với cụm điểm LiDAR bên trong box. **Bác bỏ nếu** trên mọi lô (xét box có ≥ 10 điểm bên trong `ctx.points_in`), `|median(Δx)| ≤ 0,25 m` và `|median(Δy)| ≤ 0,25 m` (độ lệch dọc/ngang trong hệ box đều ≤ 0,25 m).
- **H4 (`L-YAW` — ngược hướng hàng loạt):** Có lô bị lỗi ngược hướng (`yaw` lệch khoảng 180°), đặc biệt cần kiểm tra `Cyclist` (nhiều nhất ở `lo1` = 69 và `lo6` = 59) so với `Car` gần nhất trong 8 m. **Bác bỏ nếu** trên mọi lô có ≥ 5 cặp `Cyclist–Car` trong bán kính 8 m, tỉ lệ `Cyclist` lệch `yaw > 135°` thấp hơn 25% **và** các box mở xem ảnh camera ở Vòng 2 đều đúng hướng.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (`z − h/2`) | Car, Truck, Bus, Cyclist, Pedestrian (`n ≥ 5`) | `REF_BASE` trong README (`Car −1,74`, `Truck −1,65`, `Bus −1,73`, `Cyclist −1,56`, `Pedestrian −1,46` m) | `|median − REF_BASE| > 0,25 m` |
| Trung vị độ lệch đáy box so với mặt đất (`(z − h/2) − ctx.ground_z`) | Car, Truck, Bus, Cyclist, Pedestrian (`n ≥ 5` có `ground_z`) | Mặt đất quanh box (`0 m`) và các lô còn lại | `|median| > 0,25 m` |
| Trung vị dài, rộng, cao và tỉ lệ box nằm trong Bảng 4.3 | Car, Truck, Bus, Cyclist, Pedestrian (`n ≥ 5`) | Bảng 4.3 trong README (và `Car 4,42 × 1,80 × 1,55 m`) | Tỉ lệ ngoài Bảng 4.3 > 15% hoặc trung vị `l/w/h` vượt biên Bảng 4.3 (hoặc `Car` lệch > 10% so với chuẩn) |
| Độ lệch giữa tâm box và tâm các điểm bên trong (`ctx.points_in`) | Tất cả class (box có ≥ 10 điểm bên trong, `n ≥ 5`) | `0 m` (và so với các lô còn lại) | `|median(Δx)| > 0,25 m` hoặc `|median(Δy)| > 0,25 m` |
| Tỉ lệ `Cyclist` lệch `yaw > 135°` so với `Car` gần nhất trong 8 m (`ctx.neighbors`) | Cyclist (cặp với Car) | Các lô còn lại; **bắt buộc xác nhận bằng ảnh camera ≥ 2 lần** | Tỉ lệ ≥ 25% (khi có ≥ 5 cặp) |
| Tỉ lệ box bị cảnh báo theo từng mã E (`E2`, `E3`, `E6`) | Tất cả class và theo từng class (`n ≥ 5`) | Các lô còn lại trong cùng bộ 6 lô | `E2 > 20%`, `E3 > 10%`, hoặc `E6 > 25%` (với `E6` luôn đối chiếu khoảng cách/bị che) |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 3 | 2 | 2 | 7 |
| lo2 | 0 | 3 | 2 | 2 | 7 |
| lo3 | 0 | 3 | 2 | 2 | 7 |
| lo4 | 0 | 3 | 2 | 1 | 6 |
| lo5 | 0 | 3 | 2 | 1 | 6 |
| lo6 | 0 | 3 | 2 | 2 | 7 |
| **Cộng** | **0** | **18** | **12** | **10** | **40** |

*Lưu ý: `T1 đã mở = 0` vì T1 đo trên 1 frame Day 24 (không thuộc 6 lô `lo1`–`lo6`). Nếu thực tế có mở box thuộc 6 lô ở T1, sẽ ghi nhận vào `audit_log.csv` và trừ vào cột Dự phòng.*

Cách rút box:
- **Lô bị script cảnh báo (Vòng 2):** Mở 2 box bị cảnh báo nặng nhất (độ lệch lớn nhất theo đúng chỉ số gây cảnh báo) + 1 box ngẫu nhiên (dùng seed cố định `T045`) trong bán kính 50 m.
- **Lô không bị script cảnh báo (Vòng 2):** Mở 3 box ngẫu nhiên (seed `T045`) trải đều các frame/class chính để tránh bỏ sót lỗi cả lô.
- **Xác minh sau sửa (Vòng 3):** Mở 2 box *khác* với Vòng 2 trong cùng lô (ưu tiên class chính hoặc class bị cảnh báo) để kiểm tra phép sửa có hiệu quả và không làm hỏng box vốn đúng.
- **Dự phòng (10 lượt):** Chỉ dùng khi cần xác nhận thêm nghi vấn biên, xem thêm ảnh camera cho `L-YAW` (ít nhất 2 lần), hoặc kiểm tra các class ít box ở `lo2` (`Truck`/`Bus`) hay lỗi lẻ bất thường.

## 4. Khi nào dừng, khi nào kết luận

- **Script cảnh báo một batch:** Mở tối đa **3 box** ở Vòng 2 (dùng thêm tối đa 1–2 lượt từ Dự phòng nếu bằng chứng còn mâu thuẫn), xem góc nhìn bên (side view), góc nhìn trên (BEV/point cloud) và ảnh camera để xác nhận trước khi sửa cả batch.
- **Coi batch không có lỗi hàng loạt khi:** Tất cả chỉ số ở mục 2 nằm trong ngưỡng (không bị cảnh báo trên class có `n ≥ 5`) hoặc độ lệch giống hệt mức nền của các lô còn lại (đặc trưng của model); vẫn mở ngẫu nhiên **3 box** ở Vòng 2 để tránh bỏ sót.
- **Kết luận là lỗi hàng loạt khi:** Script cảnh báo rõ rệt trên một class có đủ box (`n ≥ 5`, độ lệch vượt ngưỡng và nổi bật hơn hẳn các lô khác) **và** ít nhất 2/3 box mở xem trực tiếp xác nhận cùng một kiểu lỗi, cùng chiều lệch (với `L-YAW` bắt buộc có ≥ 2 ảnh camera xác nhận). Khi sửa xong ở T4, mở lại ít nhất 2 box khác để xác minh và chạy lại `batch_checks.py --fixed ket-qua` trước khi quyết định Release / Hold / Rework.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- (Chưa có thay đổi sau khóa.)
