# Báo cáo cá nhân · Day 25

- **MSSV:** 03281
- **Họ và tên:** Nguyễn Viết Minh Hoàng
- **Nhóm:** T045 · Lớp K5-L2A
- **Mã vai:** P5

## Phần việc

| Chặng / Vòng | Lô | Việc đã làm | Bằng chứng |
| --- | --- | --- | --- |
| T4 · Vòng 1 | lo6 | Đọc `batch_report.json` của `lo6`, phát hiện lỗi cả lô `L-Z` (`+0,52` đến `+0,56 m`, `70,3 %` cờ `E2`), đề xuất `--dz -0.5` và bàn giao P1 | [TK-3.md](../../ket-qua/tickets/TK-3.md), [batch_report.json](../../ket-qua/batch_report.json) |
| T4 · Vòng 2 | lo5 | Mở 3 box trên `lo5` (2 box ma `E6` điểm thấp + 1 Car thật `OK`), xác nhận `lo5` là `L-NONE`, lọc xóa 44 box ma chắc chắn bằng `fix_lot.py --drop` ra `lo5_fixed.json` | [audit_log.csv](../../ket-qua/audit_log.csv), [fix_log.csv](../../ket-qua/fix_log.csv), [lo5_fixed.json](../../ket-qua/lo5_fixed.json) |
| T4 · Vòng 3 | lo4 | Mở 2 box khác vòng 2 trên `lo4_fixed.json` (`s03f52:p3` Car OK; `s02f06:p14` Bus vẽ mới rộng `3,20 m` hơi vượt Bảng 4.3) | [audit_log.csv](../../ket-qua/audit_log.csv) dòng lo4 `pass=3` |
| T5 · Phiếu lỗi | lo5, lo6 | Viết 3 phiếu lỗi chi tiết `TK-1` (box ma `E6`), `TK-2` (bỏ sót `Bus`/`Truck` ở 5/6 lô), `TK-3` (lỗi `L-Z` ở `lo6`) | [TK-1.md](../../ket-qua/tickets/TK-1.md), [TK-2.md](../../ket-qua/tickets/TK-2.md), [TK-3.md](../../ket-qua/tickets/TK-3.md) |
| T6–T8 · Tổng hợp | Cả 6 lô | Chấm QC 10 box `lo4`, tổng hợp `decision.md`, `diagnosis.json`, `group_report.md` và slide `present.pdf` | [qc.csv](../../ket-qua/qc.csv), [decision.md](../../ket-qua/decision.md), [diagnosis.json](../../ket-qua/diagnosis.json), [present.pdf](../../ket-qua/present.pdf) |

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Tham chiếu kết quả đo mốc T1 chung của nhóm | Lọc box ma tốn ít công (`0,3/xóa`), nhưng bỏ sót xe cỡ lớn tốn công cao (`1,0/thêm`) | Cập nhật đủ bảng 3 lệnh `prelabel.py cost` trên frame Day 24 vào `prelabel_report.md` |
| Lô của tôi ở vòng 1 (lo6) | Chắc chắn lỗi cả lô `L-Z` (`+0,5 m`) | Cả 3 class cùng bay cao hơn mặt đất: Car `+0,518 m`, Cyclist `+0,555 m`, Pedestrian `+0,873 m`; `rate_E2 = 0,703` (`135/192` box) | Viết phiếu [TK-3.md](../../ket-qua/tickets/TK-3.md) và bàn giao P1 chạy `fix_lot.py --dz -0.5` |
| Lô của tôi ở vòng 2 (lo5) | Không có lỗi cả lô (`L-NONE`); chỉ có lỗi lẻ box ma `E6` ở `pp_score` thấp và lỗi nền bỏ sót `Bus`/`Truck` | Car `4,12 × 1,74 × 1,50 m`, offset mặt đất Car `+0,143 m`, Cyclist `+0,026 m`. Các box `E6` như `s02f33:p2` (`score=0,22`, 1 điểm) và `s01f18:p21` (`score=0,22`, gốc cây) là box ma rõ ràng; tại `s01f18` thấy xe buýt xanh–trắng không có box | Xóa chắc chắn 44 box ma bằng `--drop` (giữ nguyên các box sau bụi cây kín), mở [TK-1.md](../../ket-qua/tickets/TK-1.md) và [TK-2.md](../../ket-qua/tickets/TK-2.md) |
| Lô của tôi ở vòng 3 (lo4) | `Car` đã hết co nhỏ nhưng `Bus` mới vẽ vượt Bảng 4.3 → nên `Hold` để rà soát | `s03f52:p3` (Car, `pp_id=706`) sau sửa `4,20 × 1,80 × 1,70 m`, đáy khớp mặt đất `0,00 m` → OK; nhưng `s02f06:p14` (Bus vẽ mới) rộng `3,20 m` (và trung vị 6 Bus là `3,56 m`, `in_table_bus = 0,00`) | Ghi nhận vào vòng 3 và chấm kỹ 10 box QC của `lo4` (thấy 2/2 Bus dính `E3`) |
| Một cảnh báo của script mà tôi cho là nhầm | `batch_rule_ground_offset` báo `L-Z` cho `lo5` chỉ vì `Pedestrian` (`+0,494 m`, `n=10`) | `Car` (`+0,143 m`, `n=114`) và `Cyclist` (`+0,026 m`, `n=49`) đều bình thường; `Pedestrian` chỉ có 10 box trong đó 7 box là box ma gắn lên tán/gốc cây trên dải phân cách | Sau khi xóa 7 box ma `Pedestrian`, `Pedestrian` chỉ còn 3 box thật và cảnh báo `L-Z` trên `lo5` biến mất hoàn toàn |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | `lo5` · `s01f18` · `p21` (`Pedestrian`, `pp_id=487`) | Có hơn 5 điểm LiDAR nên không bị cờ `E6` tự động, dễ tưởng là người đi bộ đứng bên dải phân cách | Mở CVAT đối chiếu camera `cam01` và LiDAR thấy đó là thân/gốc cây (`1,17 × 0,87 × 1,86 m`, `score=0,22`) → đã xóa bằng `--drop` |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: ban đầu khi đọc sơ qua `lo4` đã được P4 sửa tay hết co nhỏ `Car`, tôi định đề xuất `Release`; nhưng khi trực tiếp mở vòng 3 và chấm 10 box QC của `lo4` thấy cả 2/2 box `Bus` vẽ mới đều dính `E3` (rộng `3,68 m` và `4,29 m` vượt trần Bảng 4.3 `3,1 m`) cùng số box giảm gần một nửa (`170 → 102`), tôi đã đổi sang **`Hold`** (`root_cause: "nhãn"`) để tránh rủi ro Release một lô có sai số sửa tay hàng loạt trên class `Bus`.

## Exit ticket

**1. Lỗi cả lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
Lỗi một box chỉ là sai sót cá biệt ở vài đối tượng (như box ma `E6` ở `lo5` khi `pp_score < 0,30`, chỉ ảnh hưởng `5,5 %` số box và không làm lệch trung vị hình học của lô). Lỗi cả lô là sai lệch hệ thống lặp đi lặp lại cùng chiều trên toàn bộ một class hoặc cả lô, tách biệt rõ so với các lô còn lại. Ví dụ mã **`L-Z`** ở `lo6`: trên `prelabel.json` gốc, `batch_rule_ground_offset` đo được `median_ground_offset_car = +0,518 m` (`n=117`) và `median_ground_offset_cyclist = +0,555 m` (`n=56`), làm `rate_E2` vọt lên **`0,703`** (trong khi `lo5` sạch chỉ có `+0,143 m` và `+0,026 m`, `rate_E2 = 0,335`). Bất kỳ ai cũng xác minh được bằng `python src/batch_checks.py data` và mở xem góc nhìn bên của `lo6`.

**2. Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
Giữ phép sửa khi chỉ số lỗi giảm rõ rệt về vùng bình thường, không làm tăng cờ lỗi ở class khác và vượt qua kiểm tra chéo vòng 3 trên các box độc lập; hoàn tác hoặc trả về `Rework`/`Hold` nếu làm tệ hơn hoặc sinh lỗi mới. Ví dụ ở `lo5` sau khi xóa 44 box ma bằng `--drop`: cờ `E6` giảm từ **`10 → 3` box** (`rate_E6: 0,055 → 0,022`), `Pedestrian E3` giảm **`3 → 0`**, `Car` trong Bảng 4.3 tăng **`0,691 → 0,767`** và cảnh báo nhầm `L-Z` biến mất hoàn toàn; ở vòng 3, P1 mở 2 box `Car` khác (`s01f18:p4` và `s01f40:p5`) đều `OK` và giữ nguyên xe thật, cộng thêm QC 8/8 `OK` → đủ bằng chứng giữ và `Release`.

**3. Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
Nhóm chọn **`Hold`** (vì dưới ngưỡng tối thiểu 8 box/lô để kết luận Release), xem hết cả 7 box, và ghi rõ ở hai nơi: ghi số box thực tế cùng lý do trong **`ket-qua/decision.md`**, và trong **`ket-qua/diagnosis.json`** ghi `"verdict": "Hold"`, `"root_cause"` hợp lệ (`nhãn`, `model`, `cảm biến`, hoặc `quy trình`) kèm trường **`"qc_shortfall"`** (ví dụ `"Còn 7 box đủ điều kiện trong bán kính 50 m sau sửa"`), giữ nguyên `Hold` đến khi nộp.
