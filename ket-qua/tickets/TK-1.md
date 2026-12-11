# TK-1 · Box ma (False Positive) điểm tin cậy thấp trên mặt đường trống và gốc cây ở lo5

- **Mã:** TK-1
- **Batch:** lo5
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở (Coach ghi: tiếp nhận / cần thêm bằng chứng / từ chối)
- **Kiểu:** E6
- **Hiện tượng:** `lo5` có 10/123 box `Car` (`8,1%`) chứa `< 5` điểm LiDAR (cờ `E6`), kèm box ma `Pedestrian` gắn nhầm lên thân cây/bụi cây trên dải phân cách; phần lớn có `pp_score` thấp (`0,19–0,31`).
- **Bằng chứng:** `ket-qua/flags.csv` (10 cờ `E6` trên `lo5`), `ket-qua/audit_log.csv` dòng 3 (`s02f33:p2`) và dòng 4 (`s01f18:p21`); quan sát camera `cam01` và LiDAR trên CVAT Task `42`: tại `s02f33:p2` mặt đường trống hoàn toàn không có xe, còn tại `s01f18:p21` là thân cây/bụi cây trên dải phân cách.
- **Ví dụ:** `s02f33`, `p2` (`Car`, `pp_id=166`, `score=0.22`, chỉ `1` điểm LiDAR ở khoảng cách `18,0 m`); `s01f18`, `p21` (`Pedestrian`, `pp_id=487`, `score=0.22`, kích thước `1,17 × 0,87 × 1,86 m` trên gốc cây); `s04f58`, `p12` (`Car`, `pp_id=289`, `score=0.19`, `1` điểm LiDAR).
- **Tác động:** Ảnh hưởng khoảng `10` box `Car` (`8,1%`) và một số box `Pedestrian` gần dải phân cách; nếu Release trực tiếp vào tập huấn luyện mà không lọc hậu kỳ sẽ làm tăng báo động giả (false positive) phanh gấp cho xe tự lái, dù không phải lỗi cả lô.
- **Đề nghị:** Nâng ngưỡng lọc `score` cho `Car`/`Pedestrian` lên `>= 0,30` và thêm bước hậu xử lý loại box có `< 5` điểm LiDAR trong bán kính `30 m`, đồng thời bổ sung mẫu âm (hard negative) gốc cây/hàng rào vào tập train.
- **Đã làm:** Đã xóa 44 box ma chắc chắn 100% gồm 37 box `Car` (đường trống/tường tôn/hàng rào/vỉa hè; trong đó 9/9 box `Car` có `score < 0,29` đều là box ma) và 7 box `Pedestrian` (thân cây/cột/bụi cây) bằng `scripts/fix_lot.py --drop` vào `ket-qua/lo5_fixed.json` (giảm `182 → 138` box, cờ `E6` giảm `10 → 3`, `Pedestrian E3` giảm `3 → 0`; giữ nguyên toàn bộ xe thật và các box sau bụi cây kín như `s01f18:p9, p20`, `s05f19:p17, p25, p32` để không xóa nhầm xe bị che). `lo5` vẫn là `L-NONE` và Release; kiến nghị đội model nâng ngưỡng lọc `score >= 0,30` và bổ sung hard negative bụi cây/thân cây/hàng rào.
