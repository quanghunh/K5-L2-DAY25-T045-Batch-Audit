# Báo cáo nhóm · Day 25

- **Mã nhóm và lớp:** Nhóm **T045** · Lớp **K5-L2A**
- **Phân công:** Xem chi tiết thành viên, MSSV, mã vai `P1`–`P5` và lịch luân phiên 3 vòng T4 tại [TEAM.md](../../TEAM.md).
- **Ngân sách mở box:** Dùng **32/40 lượt** (`opened=Y` trong [audit_log.csv](../../ket-qua/audit_log.csv), còn dư 8 lượt; vòng 2 mở 20 lượt, vòng 3 xác minh 12 lượt trên đủ 6 lô).

## Tổng hợp 6 batch

| Batch | Chẩn đoán ban đầu | Phép sửa giữ lại (`final_file`) | Kết quả QC (60 box, `seed="T045"`) | Quyết định | Nguyên nhân gốc |
| --- | --- | --- | --- | --- | --- |
| `lo1` | **`L-XY`** (dịch tâm hàng loạt `~(-0,4; +0,3) m`) | Sửa tay riêng frame `s01f29` (8 box dịch tâm, xóa 29 box; 5/6 frame chưa dịch) → [lo1_fixed.json](../../ket-qua/lo1_fixed.json) | 9 box: **5/9 (`55,6 %`) `E7` chính**, 1 `E2` nặng, 1 `E2` chính | **Rework** | `quy trình` |
| `lo2` | **`L-NONE`** (sạch; chỉ có lỗi lẻ `E1`/`E3`) | Sửa tay các lỗi lẻ (3 Car `E1` ở `s01f44`, 1 Bus ngắn `E3`, chỉnh nhẹ 6 frame; `145 → 141` box) → [lo2_fixed.json](../../ket-qua/lo2_fixed.json) | 10 box: **8 OK**, 1 `E3` chính, 1 `E3` nhẹ (`0` nặng) | **Release** | – |
| `lo3` | **`L-YAW`** (nghi ngờ trên `Cyclist`: `7/17 = 41,2 %` lệch `> 135°` so với Car gần nhất) | Sửa tay CVAT job 53 (`183 → 97` box) → [lo3_fixed.json](../../ket-qua/lo3_fixed.json) | 11 box: 9 OK, 1 `E2` chính, 1 `E3` nhẹ; **0/11 box `Cyclist`** trong mẫu QC; vòng 3 còn `pp_id 661` hỏng | **Hold** | `model` |
| `lo4` | **`L-SIZE`** (`Car` co nhỏ `~0,86×`: `3,54 × 1,49 × 1,27 m`, `in_table = 0,00`, `rate_E3 = 0,288`) | Sửa tay CVAT job 58 (sửa 73, xóa 89, thêm 18; `170 → 102` box; Car lên `4,18 × 1,87 × 1,58 m`) → [lo4_fixed.json](../../ket-qua/lo4_fixed.json) | 10 box: 5 OK, 3 `E3` nhẹ, **2/2 `Bus` vẽ mới dính `E3`** (1 nặng `4,29 m`, 1 chính `3,68 m`) | **Hold** | `nhãn` |
| `lo5` | **`L-NONE`** (sạch; chỉ có lỗi lẻ box ma `E6` điểm `pp_score < 0,30`) | Xóa 44 box ma chắc chắn bằng `fix_lot.py --drop` (`182 → 138` box, `E6` giảm `10 → 3`) → [lo5_fixed.json](../../ket-qua/lo5_fixed.json) | 8 box: **8/8 OK** (`0` chính, `0` nặng) | **Release** | – |
| `lo6` | **`L-Z`** (nâng cao toàn lô `+0,52` đến `+0,56 m`, `rate_E2 = 0,703`) | Hạ độ cao toàn lô bằng `fix_lot.py --dz -0.53` cho 192 box (`offset` Car `-0,012 m`, Cyclist `+0,025 m`) → [lo6_fixed.json](../../ket-qua/lo6_fixed.json) | 12 box: 7 OK, 3 `E2` chính (`25 %`), 2 `E2` nhẹ (phân bố âm/dương đối xứng, hết lệch hệ thống) | **Release** | `cảm biến` |

## Dẫn chứng trong thư mục bài nộp

- **T1 · Đo mốc đối chiếu:** [prelabel_report.md](../../ket-qua/prelabel_report.md)
- **T2 · Kế hoạch & ngân sách:** [audit_plan.md](../../ket-qua/audit_plan.md)
- **T3 · Script đo cả lô:** [src/batch_checks.py](../../src/batch_checks.py), [batch_report.json](../../ket-qua/batch_report.json), [flags.csv](../../ket-qua/flags.csv), [script_note.md](../../ket-qua/script_note.md)
- **T4 · Mở box, sửa & xác minh:** [audit_log.csv](../../ket-qua/audit_log.csv), [fix_log.csv](../../ket-qua/fix_log.csv), [batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json), cùng 6 tệp `lo1_fixed.json` … `lo6_fixed.json` trong [ket-qua/](../../ket-qua/)
- **T5 · Báo cáo lỗi model & phiếu lỗi:** [model_defect_report.md](../../ket-qua/model_defect_report.md), [TK-1.md](../../ket-qua/tickets/TK-1.md) (box ma `E6` ở `lo5`), [TK-2.md](../../ket-qua/tickets/TK-2.md) (bỏ sót `Bus`/`Truck` ở 5/6 lô), [TK-3.md](../../ket-qua/tickets/TK-3.md) (lỗi `L-Z` `+0,5 m` ở `lo6`)
- **T6 · QC & quyết định:** [qc.csv](../../ket-qua/qc.csv), [decision.md](../../ket-qua/decision.md), [diagnosis.json](../../ket-qua/diagnosis.json)
- **T7–T8 · Trình bày:** [present.pdf](../../ket-qua/present.pdf)

## Kết luận sau phản biện và điều nhóm bỏ sót

- **Điểm làm tốt:** Phát hiện trúng cả 4 nhóm lỗi hệ thống (`L-Z` ở `lo6`, `L-SIZE` ở `lo4`, `L-XY` ở `lo1`, nghi `L-YAW` ở `lo3`), tách bạch đúng 2 lô sạch (`lo2`, `lo5`), giữ ngân sách trong giới hạn (`32/40` lượt), và sửa hàng loạt chuẩn dung sai cho `lo6` (`--dz -0.53` đưa độ lệch mặt đất từ `+0,52 m` về `-0,012 m`).
- **Điều nhóm bỏ sót:**
  1. **Sửa tay thay vì dùng phép biến đổi hàng loạt (`fix_lot.py`) ở `lo1` và `lo4`:** Ở `lo1`, sửa tay chỉ xử lý được 1/6 frame (`s01f29`) và xóa quá tay (`37 → 9` box), khiến 5/6 frame vẫn còn `L-XY` và buộc phải `Rework`. Ở `lo4`, sửa tay xóa `89/170` box và vẽ 6 `Bus` rộng vượt trần Bảng 4.3 (`3,56 m`), trong khi một lệnh `fix_lot.py --class Car --scale-l 1.18 --scale-w 1.18 --scale-h 1.18 --keep-base` sẽ đồng đều và ít công sửa hơn nhiều.
  2. **Script `batch_rule_xy_offset` bỏ sót `lo1`:** Chỉ lấy tâm cụm điểm *bên trong* box hiện tại (`ctx.points_in`) nên khi box bị dịch `~0,5 m`, phần cụm điểm rơi ra ngoài box không được tính, khiến `median_dx/dy` dưới ngưỡng `0,25 m` và không bật cờ `L-XY`. Cần đo thêm trên vùng mở rộng quanh box (`+0,8 m`).
  3. **Thiếu xác minh camera cho `lo3` (`L-YAW`) và rút `qc.csv` sớm trước khi merge hết `_fixed.json`:** Ở `lo3` chưa có đủ 2 lần kiểm ảnh camera cho `Cyclist`, đồng thời nhóm phải rút lại `qc.csv` sau khi đủ 6 tệp `_fixed.json` để khớp `lot_sha256`.
- **Giữ hay đổi quyết định sau phản biện:** Nhóm giữ nguyên bộ quyết định đã khóa (`lo1: Rework`, `lo2/lo5/lo6: Release`, `lo3/lo4: Hold`) vì mọi lô còn rủi ro (`lo1`, `lo3`, `lo4`) đều đã có bằng chứng định lượng từ vòng 3 và QC 60 box; nếu sau phản biện T8 cần điều chỉnh, nhóm sẽ bổ sung bằng tệp `ket-qua/verdict_revised.json` riêng mà không sửa `diagnosis.json` đã khóa.
