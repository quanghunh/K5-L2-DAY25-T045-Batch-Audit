# Báo cáo cá nhân · Day 25

- **MSSV:** 03122 (5 số cuối)
- **Họ và tên:** Võ Khắc Xuân Nguyên
- **Nhóm:** T045 · Lớp K5-L2A
- **Mã vai:** P3

## Phần việc

| Vòng / Chặng | Lô | Việc đã làm | Bằng chứng |
| --- | --- | --- | --- |
| T2 · Kế hoạch | Toàn nhóm | Chạy `check_setup.py --data data --counts`, lập kế hoạch kiểm định (4 giả thuyết có ngưỡng bác bỏ, 6 thống kê script, chia ngân sách đúng 40 lượt) và push mốc `plan` | [audit_plan.md](../../ket-qua/audit_plan.md) |
| T3 · Script | lo1–lo6 | Viết thêm 5 hàm `batch_rule_*` (`ground_offset`, `size`, `xy_offset`, `cyclist_yaw`, `flag_rates`), chạy tạo báo cáo và ghi chú cảnh báo nhầm | [batch_checks.py](../../src/batch_checks.py), [batch_report.json](../../ket-qua/batch_report.json), [flags.csv](../../ket-qua/flags.csv), [script_note.md](../../ket-qua/script_note.md) |
| 1 · Đọc báo cáo script | lo4 | Đọc `batch_report.json` của lo4, phát hiện `L-SIZE` rõ trên Car (`in_table_4_3 = 0,00`, `rate_E3 = 0,288`), bàn giao P4 mở xác nhận | [batch_report.json](../../ket-qua/batch_report.json) |
| 2 · Mở box và sửa | lo3 | Mở 3 box Cyclist (`s03f14:p17`, `s03f45:p3`, `s05f24:p26`) đối chiếu cờ `L-YAW`, sửa tay toàn lô trên CVAT (job 53), xuất bằng `quality_3d.py fetch-job` và cập nhật `audit_log.csv`, `fix_log.csv` | [audit_log.csv](../../ket-qua/audit_log.csv) dòng lo3, [fix_log.csv](../../ket-qua/fix_log.csv) dòng lo3, [lo3_fixed.json](../../ket-qua/lo3_fixed.json) |
| 3 · Xác minh sau sửa | lo1, lo2 | Mở 4 box chưa mở ở vòng 2 (2 box mỗi lô), ghi 4 dòng `pass=3` vào `audit_log.csv` và cột `rechecked` dòng lo1, lo2 của `fix_log.csv`: lo2 đạt 2/2, lo1 đạt 0/2 (5/6 frame chưa dịch tâm) | [audit_log.csv](../../ket-qua/audit_log.csv) dòng lo1, lo2 `pass=3`, [fix_log.csv](../../ket-qua/fix_log.csv), [lo1_fixed.json](../../ket-qua/lo1_fixed.json), [lo2_fixed.json](../../ket-qua/lo2_fixed.json) |

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Tôi không trực tiếp lưu số T1 trong repo này *(bổ sung frame Day 24 nếu có)* | – | Đối chiếu `prelabel_report.md` của nhóm |
| Lô của tôi ở vòng 1 (lo4) | Nghi lỗi cả lô `L-SIZE` trên Car | Trung vị Car 3,54 × 1,49 × 1,27 m (thấp hơn hẳn 3,99–4,12 × 1,72–1,74 × 1,49–1,50 m ở lo1/3/5/6); trong Bảng 4.3 = 0,00; tỉ lệ E3 = 0,288 (lô khác ≤ 0,016) | Bàn giao P4 mở 3 box Car và kiểm tra hệ số co giãn trước khi sửa |
| Lô của tôi ở vòng 2 (lo3) | Sửa tay toàn lô trên CVAT (job 53); sau sửa hết `L-Z`, `L-YAW`, `L-OTHER`, chỉ còn `L-SIZE` nền | Trước sửa: 183 box (Car 138, Cyclist 38, Pedestrian 7), bị báo `L-YAW` (7/17 = 41,2%), `L-Z` (Pedestrian −1,73 m, n = 7), `L-OTHER` (`rate_E2` = 0,257). Sau sửa: 97 box tổng / 92 box ≤ 50 m (Car 4,25 × 1,77 × 1,51 m, trong Bảng 4.3 = 0,69), gắn lại Truck = 2, Bus = 2 | Xuất lại `lo3_fixed.json` sau khi sửa `pp_id` 661 (`s05f24`), chạy lại `batch_report_sau_sua.json`, nhờ P4 xác minh lại |
| Lô của tôi ở vòng 3 (lo1, lo2) | lo2: bản sửa đạt, giữ. lo1: bản sửa chưa phủ hết lô, lỗi `L-XY` còn trên 5/6 frame → đề xuất Rework | lo2 · `s01f05:p24` (Car, `CVAT-7794`, 14,3 m) và `s05f28:p30` (Car, `CVAT-7912`, 7,6 m): đáy lệch mặt đất +0,03 m, khớp cụm điểm (443 và 1 877 điểm) → `OK`. lo1 · `s01f59:p8` (Car, `pp_id` 337, 16,5 m) và `s03f49:p1` (Car, `pp_id` 49, 9,8 m): hai frame này chưa được dịch tâm; dịch thử (−0,35; +0,35) m làm số điểm LiDAR trong box tăng 229 → 406 (+77 %) và 468 → 1 020 (+118 %) → `E7`, cùng hướng lệch P2 đã sửa ở `s01f29` (−0,43; +0,34) m | lo1: áp phép dịch `--dx -0.43 --dy 0.34` cho 5 frame còn lại (`s01f59`, `s03f21`, `s03f49`, `s04f15`, `s05f39`), chạy lại `batch_report_sau_sua.json`, mở lại 2 box khác để xác minh; trước khi làm xong, lô giữ quyết định Rework trong `decision.md` |
| Một cảnh báo của script mà tôi cho là nhầm | `L-SIZE` đồng loạt trên lo1/2/3/5/6 và `L-YAW` ở lo3 | Ngưỡng "ngoài Bảng 4.3 > 15 %" báo cả lo1/3/5/6 dù `rate_E3` chỉ 0,000–0,016 (thiên lệch nền của model). Với `L-YAW`, so góc với Car gần nhất trong 8 m dễ nhầm khi Cyclist đi ngược chiều | So chéo giữa 6 lô thay vì dùng ngưỡng tuyệt đối; với `L-YAW` luôn xem ảnh camera |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | lo3 · s05f24 · `p15` (`pp_id` 661, Cyclist) | Chiều rộng 1,27 m (quá rộng), đáy −1,98 m (chìm dưới mặt đường so với −1,56 m) và hướng `yaw` = 4,45 rad bị lệch (phát hiện qua vòng 3 của P4) | Đã quay lại CVAT sửa box 661; cần xuất lại `lo3_fixed.json` và chạy lại `batch_report_sau_sua.json` |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: ban đầu nhìn `batch_rule_cyclist_yaw` báo 7/17 (41,2%) ở lo3 tôi định coi cả lô bị lật `yaw`; nhưng khi mở trực tiếp trên CVAT và đối chiếu camera, tôi thấy phải rà từng box để tránh xoay nhầm xe đúng hướng, và thực tế vẫn còn sót box lỗi (`pp_id` 661 ở `s05f24`) mà vòng 3 của P4 mới bắt ra.

## Exit ticket

**1. Lỗi cả lô khác lỗi một box thế nào?**
Lỗi một box (`E1–E8`) chỉ xảy ra rải rác ở từng vật thể do model đoán nhầm cục bộ (như một box ma `E6` hoặc một xe lệch hướng), còn lỗi cả lô (`L-*`) là cùng một kiểu lệch lặp lại có hệ thống trên cả một class hoặc cả lô nên lộ rõ trên thống kê trung vị. Ví dụ `L-SIZE` ở lo4 (`batch_report.json`): Car (n = 135) có trung vị 3,54 × 1,49 × 1,27 m, tỉ lệ trong Bảng 4.3 = 0,00 và `rate_E3` = 0,288 (trong khi lo1/3/5/6 chỉ ≤ 0,016). Người khác xác minh bằng cách chạy lại `python src/batch_checks.py data`.

**2. Sau một phép sửa, bằng chứng nào cho tôi giữ hay hoàn tác?**
Giữ nếu chỉ số gây cảnh báo của cả lô cải thiện rõ rệt trên `batch_report_sau_sua.json` mà không sinh cảnh báo mới, và người khác xác minh trên ít nhất 2 box *khác* ở vòng 3 đều khớp LiDAR/camera. Ở lo3: trước sửa có 183 box và bị báo `L-Z`, `L-YAW` (41,2%), `L-OTHER` (`rate_E2` = 0,257); sau sửa còn 92 box ≤ 50 m, Car 4,25 × 1,77 × 1,51 m (trong Bảng 4.3 = 0,69 vs 0,61 trước đó), hết `L-Z`, `L-YAW`, `L-OTHER`. Nếu bản sửa làm chỉ số tệ đi hoặc còn lỗi nghiêm trọng (như `pp_id` 661 do P4 phát hiện ở vòng 3) thì phải sửa lại hoặc hoàn tác.

**3. Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
Chọn **Hold** (giữ đến lúc nộp vì dưới ngưỡng tối thiểu 8 box/lô). Lệnh rút mẫu QC lấy hết 7 box của lô đó và bù từ lô khác cho đủ 60 box; nhóm xem hết cả 7 box, ghi quyết định và lý do vào `ket-qua/decision.md`, và ghi thêm trường `qc_shortfall` (ví dụ: `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`) trong `ket-qua/diagnosis.json`.
