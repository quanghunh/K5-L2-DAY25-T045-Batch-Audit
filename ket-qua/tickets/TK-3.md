# TK-3 · Toàn bộ lo6 bị nâng độ cao +0,5 m so với mặt đường (L-Z)

- **Mã:** TK-3
- **Batch:** lo6
- **Mức:** nang (nặng)
- **Trạng thái:** mở (Coach ghi: tiếp nhận / cần thêm bằng chứng / từ chối)
- **Kiểu:** L-Z
- **Hiện tượng:** Cả 3 class trong `lo6` (`192` box trong bán kính `50 m`) đều lơ lửng cao hơn mặt đất khoảng `+0,52` đến `+0,56 m`, làm `70,3%` tổng số box (`135/192`) dính cờ `E2`.
- **Bằng chứng:** `ket-qua/batch_report.json` (`batch_rule_base` cảnh báo `lo6: L-Z`): `Car` (`n=128`) có `median_base = -1,230 m` so với tham chiếu `-1,74 m` (lệch mặt đất `ctx.ground_z` là `+0,518 m`, `e2_rate = 0,711`); `Cyclist` (`n=59`) có `median_base = -0,890 m` so với `-1,56 m` (lệch mặt đất `+0,555 m`, `e2_rate = 0,678`, trung vị có `16` điểm bánh xe/chân nằm phía dưới đáy box); `Pedestrian` (`n=5`) có `e2_rate = 0,800` (so với `lo3` sạch chỉ có `Car base = -1,72 m`, lệch đất `+0,049 m`).
- **Ví dụ:** `s01f43`, `p10` (`Car`, `pp_id=185`, `base = -1,29 m` vs `ground_z = -1,81 m`, lệch `+0,53 m`); `s01f43`, `p11` (`Car`, `pp_id=81`, `base = -1,21 m` vs `ground_z = -1,79 m`, lệch `+0,58 m`); `s01f43`, `p7` (`Cyclist`, `pp_id=620`, `base = -0,78 m` vs `ground_z = -1,34 m`, lệch `+0,56 m`).
- **Tác động:** Ảnh hưởng toàn bộ `192` box (`Car`, `Cyclist`, `Pedestrian`) của `lo6`; nếu Release bản gốc, IoU 3D giảm mạnh và toàn bộ hộp đều sai độ cao mặt đường (`E2`), đẩy công sửa thủ công lên rất cao.
- **Đề nghị:** Kiểm tra lại tham số hiệu chuẩn trục `z` (offset độ cao cảm biến LiDAR hoặc phép đổi hệ tọa độ z trong pipeline xuất pre-label của `lo6`) trước khi chạy suy luận lô mới.
- **Đã làm:** `P5` phát hiện ở Vòng 1 từ `batch_report.json` và bàn giao `P1` mở box xác nhận góc nhìn bên ở Vòng 2 để áp dụng phép sửa hàng loạt `scripts/fix_lot.py data/lo6/prelabel.json --out ket-qua/lo6_fixed.json --dz -0.5` rồi xác minh lại ở Vòng 3.
