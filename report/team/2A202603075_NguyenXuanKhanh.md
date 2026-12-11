# Báo cáo cá nhân · Day 25

- **MSSV:** 03075 (5 số cuối của 2A202603075)
- **Họ và tên:** Nguyễn Xuân Khánh
- **Nhóm:** T045 · Lớp K5-L2
- **Mã vai:** P2

## Phần việc

| Vòng T4 | Lô | Việc đã làm | Bằng chứng |
| --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo3 | Đối chiếu `batch_checks.py` trên dữ liệu gốc `lo3` (`183` box trong 50 m; Car `n=138`, Cyclist `n=38`, Pedestrian `n=7`); chưa có tệp `batch_report.json` lưu trong `ket-qua/` | `src/batch_checks.py` trên `data/lo3/prelabel.json` |
| 2 · Mở box và sửa | lo1 | Mở và sửa tay trên CVAT tại frame `s01f29` (`11` dòng `opened=Y`, `pass=2` trong `audit_log.csv`: `6 E7`, `2 E6`, `2 E3`, `1 E5`), xuất `lo1_fixed.json` (`220 → 192` box: xóa `29` box, thêm `1` Truck, sửa `8` Car; `5` frame còn lại giữ nguyên) | [audit_log.csv](../../ket-qua/audit_log.csv) dòng lo1, [lo1_fixed.json](../../ket-qua/lo1_fixed.json) |
| 2 · Mở box và sửa | lo2 | Mở và sửa tay trên CVAT cả `6` frame (`s01f05`, `s01f44`, `s02f22`, `s03f33`, `s04f12`, `s05f28`; `57` dòng `opened=Y`, `pass=2`: `27 E3`, `10 E7`, `7 E6`, `5 E4`, `3 E1`, `3 E5`, `2 E2`), xuất `lo2_fixed.json` (`145 → 141` box) | [audit_log.csv](../../ket-qua/audit_log.csv) dòng lo2, [lo2_fixed.json](../../ket-qua/lo2_fixed.json) |
| 3 · Xác minh sau sửa | lo6 | Chưa có `lo6_fixed.json` và chưa có dòng `pass=3` trong `audit_log.csv` để xác minh sau sửa | – |

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Chưa có số liệu T1 trong `ket-qua/prelabel_report.md` (hiện là tệp mẫu trống) | – | Hoàn tất hoặc đối chiếu `prelabel_report.md` của nhóm |
| Lô của tôi ở vòng 1 (lo3) | Chưa thấy lỗi cả lô (`L-NONE` thực tế; script chỉ báo `L-Z` do mẫu Pedestrian nhỏ) | `batch_checks.py` trên `data/lo3`: Car (`n=138`) `4,02 × 1,74 × 1,50` m, đáy `-1,72` m (`base - ground_z = +0,049` m); Cyclist (`n=38`) `1,89 × 0,71 × 1,74` m, đáy `-1,55` m (`base - ground_z = +0,065` m); Pedestrian (`n=7`) đáy `-1,73` m (ref `-1,46` m) nhưng `base - ground_z = +0,005` m | Xuất `ket-qua/batch_report.json` và chuyển kết quả cho P3 kiểm các lỗi lẻ (vd: `7/17` Cyclist ngược chiều Car gần nhất trong 8 m) |
| Lô của tôi ở vòng 2 (lo1) | Không có lỗi cả lô `L-Z` như script báo; xuất hiện lệch tâm ngang (`E7`) có hệ thống ở `s01f29` và nhiều box bị xóa ở frame này | Gốc (`220` box, `219` trong 50 m): `batch_rule_base` báo `L-Z` do đáy Cyclist `-1,183` m (`n=69`, ref `-1,56`) và Pedestrian `-1,14` m (`n=9`, ref `-1,46`), nhưng `base - ground_z` chỉ `+0,068` m (Car), `+0,209` m (Cyclist), `+0,125` m (Pedestrian) vì mặt đất quanh Cyclist cao hơn (`-1,471` m). Sửa tay `s01f29`: `8` Car dịch `dx = -0,434` m (`std 0,155`), `dy = +0,343` m (`std 0,083`); xóa `29/37` box, thêm `1` Truck; cờ script giảm `E2: 90→81`, `E6: 18→16`, `E3` giữ `2` | Rà lại `s01f29` (có box còn nhiều điểm bị xóa như `p10` `225` điểm, `p37` `434` điểm); kiểm `5` frame còn lại của `lo1` vì `pts_xy - box_xy` của Car toàn lô lệch trung vị `0,901` m; điền `fix_log.csv` và nhờ P3 xác minh vòng 3 |
| Lô của tôi ở vòng 2 (lo2) | `L-NONE` (không có lỗi cả lô, chỉ nhiều lỗi lẻ E1–E7 rải khắp `6` frame) | Gốc (`145` box, `114` trong 50 m): không cờ lô (`Car 4,39 × 1,83 × 1,56` m, đáy `-1,75` m; `Cyclist 1,95 × 0,78 × 1,48` m, đáy `-1,44` m; `26` cờ box: `15 E2`, `10 E3`, `1 E6`). Sau sửa (`141` box, `109` trong 50 m): Car `4,42 × 1,89 × 1,57` m (trong Bảng 4.3: `0,51 → 0,57`), Bus `9,36 → 11,24` m (trong Bảng 4.3: `0,50 → 1,00`), cờ script `E2: 15→10`, `E6: 1→0`, `E3: 10→11`; `57` dòng sửa tay gồm `5 E4` (`Truck → Car`), `3 E1` (quay `167°–179°`) | Điền `fix_log.csv` dòng `lo2`; siết lại `11` box còn cờ `E3` (Cyclist trong Bảng 4.3 giảm `0,53 → 0,48`, Car còn `4 E3`) và gửi P3 xác minh vòng 3 |
| Lô của tôi ở vòng 3 (lo6) | Chưa thực hiện xác minh sau sửa | Trên dữ liệu gốc `lo6` (`192` box trong 50 m), script báo `L-Z` nặng ở cả 3 class (`median_base` Car `-1,23`, Cyclist `-0,89`, Pedestrian `-0,852` m; `base - ground_z = +0,518 / +0,555 / +0,873` m) | Đợi `lo6_fixed.json` từ P1 rồi mở ít nhất `2` box để xác minh và chạy `batch_checks.py --fixed ket-qua` |
| Một cảnh báo của script mà tôi cho là nhầm | `L-Z` của `batch_rule_base` trên `lo1` (và `lo3`) | `batch_rule_base` so `median_base` với `REF_BASE` cố định (`-1,56` m cho Cyclist) nên gắn cờ `lo1` (`-1,183` m), dù độ cao đáy so với mặt đất quanh box (`base - ground_z`) ở `lo1` chỉ `+0,209` m (Cyclist) và `+0,068` m (Car), đều dưới ngưỡng `0,25` m | Dùng `base - ctx.ground_z(box)` làm chỉ số chính cho `L-Z` thay vì chỉ so với `REF_BASE` |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | `lo2 · s01f44 · p13` (`Truck → Car`) và `lo1 · s01f29 · p21` (`Car`, `pp_id=501`) | `lo2 s01f44 p13` gốc `4,94 × 1,93 × 2,38` m lọt Bảng 4.3 của Truck (không bị cờ `E3`) nhưng nhìn cụm điểm là `Car` (`E4` `nang`, sửa thành `5,37 × 2,53 × 2,45` m). `lo1 s01f29 p21` gốc `3,80 × 1,75 × 1,64` m lọt Bảng 4.3 nhưng ngoài chỉnh tâm (`E7`) phải kéo dài thêm `+17%` lên `4,43` m (`E3`) | Kiểm tra nhãn class và kích thước theo cụm điểm thay vì chỉ dựa vào việc box có nằm trong Bảng 4.3 |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: theo `audit_report.py`, `audit_log.csv` đã ghi `68` lượt `opened=Y` (`11` ở `lo1`, `57` ở `lo2`), vượt ngân sách `40` lượt của cả nhóm (`-28` lượt) do sửa tay trực tiếp trên CVAT nhiều box lẻ ở `lo2` và xuất nhật ký từ diff JSON. Ngoài ra, ở `lo1` mới sửa `s01f29` (và xóa `29/37` box trong frame này) còn `5` frame kia chưa sửa, trong khi `lo2` sau sửa vẫn còn `11` cờ `E3` (Cyclist trong Bảng 4.3 giảm `0,53 → 0,48`), nên tôi cần rà lại các box bị xóa ở `lo1 s01f29` và hoàn thiện `fix_log.csv`.

## Exit ticket

**1. Lỗi cả lô khác lỗi một box thế nào?**
Lỗi một box chỉ xuất hiện rời rạc ở từng box (như trong `lo2`: `s01f44` có `3` Car `p29`, `p30`, `p32` ngược hướng `167°–179°` hoặc `5` box nhầm `Truck → Car`), không làm lệch thống kê chung của cả class. Lỗi cả lô làm lệch thống kê của cả một class theo cùng một hướng với độ phân tán nhỏ. Ví dụ: ở `lo6` gốc, `L-Z` đẩy trung vị đáy Car lên `-1,23` m (so với tham chiếu `-1,74` m, `n=128`) với `base - ground_z = +0,518` m; hoặc tại `lo1 s01f29`, `8` Car đều lệch cùng hướng `dx = -0,434` m (`std 0,155`), `dy = +0,343` m (`std 0,083`). Người khác xác minh bằng cách chạy `python src/batch_checks.py data` để so chỉ số giữa các lô và mở 2–3 box bất kỳ trên CVAT.

**2. Sau một phép sửa, bằng chứng nào cho tôi giữ hay hoàn tác?**
Giữ nếu chỉ số lỗi hoặc số cờ giảm về mức các lô bình thường và không phát sinh lỗi mới. Với `lo2`: trước sửa có `26` cờ box (`15 E2`, `10 E3`, `1 E6`), Bus trong Bảng 4.3 `= 0,50` (`9,36 × 2,93 × 3,04` m), Car `= 0,51`; sau sửa còn `21` cờ box (`10 E2`, `11 E3`, `0 E6`), Bus đạt `1,00` (`11,24 × 2,81 × 3,25` m), Car lên `0,57` (`4,42 × 1,89 × 1,57` m). Hoàn tác nếu chỉ số xấu đi hoặc mất dữ liệu/sinh lỗi mới (ví dụ tại `lo1`, xóa `29/37` box ở `s01f29` khiến tổng box giảm `220 → 192` và `base - ground_z` của Cyclist tăng `0,209 → 0,447` m cần rà lại trước khi giữ). Xác minh bằng cách chạy `python src/batch_checks.py data --fixed ket-qua` và mở lại ít nhất `2` box chưa mở ở vòng 2 (vòng 3, người khác mở).

**3. Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
Chọn **Hold**, vì mỗi lô cần tối thiểu `8` box trong bán kính `50` m để đủ mẫu QC cho quyết định Release (`7` box không đủ mẫu). Ghi quyết định **Hold** cùng lý do vào `ket-qua/decision.md`, và ghi `"verdict": "Hold"`, `"root_cause"` (`nhãn` / `model` / `cảm biến` / `quy trình`) kèm `"qc_shortfall"` (nêu rõ còn `7` box trong bán kính `50` m sau sửa) cho lô đó trong `ket-qua/diagnosis.json` (giữ nguyên Hold khi nộp).
