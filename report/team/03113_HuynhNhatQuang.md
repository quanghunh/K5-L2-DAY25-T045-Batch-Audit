# Báo cáo cá nhân · Day 25

- **MSSV:** 03113 (5 số cuối của 2A202603113)
- **Họ và tên:** Huỳnh Nhật Quang
- **Nhóm:** T045 · Lớp K5-L2
- **Mã vai:** P4

## Phần việc

| Vòng T4 | Lô | Việc đã làm | Bằng chứng |
| --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo5 | Đọc `batch_report.json` của lo5, đề xuất không coi là lỗi cả lô | [batch_report.json](../../ket-qua/batch_report.json) |
| 2 · Mở box và sửa | lo4 | Mở 3 box (2 box cờ nặng nhất + 1 box ngẫu nhiên seed `T045`), xác nhận Car co nhỏ, sửa tay toàn lô trên CVAT (job 58) và xuất bằng `quality_3d.py fetch-job` | [audit_log.csv](../../ket-qua/audit_log.csv) dòng lo4, [fix_log.csv](../../ket-qua/fix_log.csv) dòng lo4, [lo4_fixed.json](../../ket-qua/lo4_fixed.json) |
| 3 · Xác minh sau sửa | lo3 | Mở 2 box lo3 chưa mở ở vòng 2 (`pp_id` 233, 661, chọn ngẫu nhiên seed `T045`) để kiểm bản sửa tay của P3: 1 box đạt, 1 box còn lỗi | [audit_log.csv](../../ket-qua/audit_log.csv) dòng lo3 `pass=3` |

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Tôi không trực tiếp đo T1; dùng kết quả chung của nhóm | – | Đối chiếu `prelabel_report.md` của nhóm |
| Lô của tôi ở vòng 1 (lo5) | Không có lỗi cả lô trên Car và Cyclist | Đáy so với mặt đất: Car +0,14 m, Cyclist +0,03 m, đều dưới ngưỡng 0,25 m. Chỉ Pedestrian lệch +0,49 m nhưng n = 10. `L-SIZE` của Car (trong Bảng 4.3: 0,69) ngang các lô khác | Mở box Pedestrian và box có cờ E6 để xem là lỗi lẻ/box ma hay lỗi lô |
| Lô của tôi ở vòng 2 (lo4) | Lỗi cả lô `L-SIZE` trên Car | Trung vị Car 3,54 × 1,49 × 1,27 m so với 3,99–4,12 × 1,72–1,74 × 1,49–1,50 m ở lo1/3/5/6; trong Bảng 4.3 = 0,00 (lô khác 0,53–0,69); tỉ lệ E3 = 0,288 (lô khác ≤ 0,016) | Sửa tay trên CVAT; sau sửa Car 4,18 × 1,87 × 1,58 m, trong Bảng 4.3 = 0,42. Còn cần siết 6 Bus mới (rộng 3,56 m) và đáy Cyclist −1,92 m |
| Lô của tôi ở vòng 3 (lo3) | Bản sửa tay của P3 đúng một phần: 1/2 box đạt | `pp_id` 233 (Car, s05f12): sau sửa 4,88 × 1,90 × 1,44 m khớp cụm điểm, đáy sát mặt đường, hướng đúng → OK. `pp_id` 661 (Cyclist, s05f24): rộng 1,27 m (quá rộng), đáy −1,98 m chìm dưới mặt đường, hướng bị đổi khoảng 116° → còn lỗi | Báo P3 sửa lại box 661 rồi xuất lại `lo3_fixed.json`; ghi vào `audit_log.csv` (`pass=3`) và cột `rechecked` dòng lo3 của `fix_log.csv` |
| Một cảnh báo của script mà tôi cho là nhầm | `L-SIZE` trên Car ở cả 6 lô | Ngưỡng "ngoài Bảng 4.3 > 15 %" báo cả lo1/lo3/lo5/lo6 dù tỉ lệ E3 chỉ 0,000–0,016; đây là thiên lệch nền của model | So chéo giữa các lô thay vì ngưỡng tuyệt đối |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | lo4 · s03f52 · `pp_id` 188 | Ban đầu ghi là Car bị co nhỏ (2,86 × 1,40 × 1,18 m), định chỉ phóng to | Xem lại trên CVAT thấy model nhận nhầm vật thể nên xoá (E6) |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: với lo4 tôi chọn sửa tay từng box thay vì một phép co giãn cả lô (×1,14 / ×1,17 / ×1,17). Sửa tay gỡ được lỗi Car co nhỏ, nhưng xoá 89/170 box và thêm 18 box làm công sửa cao, và một số box mới (Bus rộng 3,56 m) vẫn nằm ngoài Bảng 4.3. Tôi còn phân vân phép co giãn cả lô có cho công sửa thấp hơn so với nhãn chuẩn hay không.

## Exit ticket

**1. Lỗi cả lô khác lỗi một box thế nào?**
Lỗi một box chỉ xuất hiện ở vài box rời rạc, còn lỗi cả lô làm lệch thống kê của cả một class theo cùng một hướng, so với các lô khác cùng model. Ví dụ `L-SIZE` ở lo4: trung vị Car 3,54 × 1,49 × 1,27 m, bằng khoảng 0,86 lần ở cả 3 chiều so với trung vị Car các lô còn lại (khoảng 4,04 × 1,73 × 1,49 m), và 0/135 box Car nằm trong Bảng 4.3. Người khác xác minh bằng cách chạy `batch_checks.py` và mở bất kỳ box Car nào của lo4 để thấy điểm LiDAR tràn ra ngoài box.

**2. Sau một phép sửa, bằng chứng nào cho tôi giữ hay hoàn tác?**
Giữ nếu chỉ số gây cảnh báo trở về mức các lô khác mà không sinh cảnh báo mới. Với lo4: trước sửa, Car trong Bảng 4.3 = 0,00 và trung vị 3,54 × 1,49 × 1,27 m; sau sửa 0,42 và 4,18 × 1,87 × 1,58 m. Hoàn tác nếu chỉ số xấu đi hoặc xuất hiện lỗi mới (ở lo4 sau sửa có Bus rộng 3,56 m và đáy Cyclist −1,92 m cần siết lại). Xác minh bằng cách mở ít nhất 2 box khác với các box đã mở ở vòng 2 (vòng 3, người khác mở) và chạy lại `batch_checks.py --fixed ket-qua`.

**3. Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
Chọn **Hold**, vì 7 box không đủ mẫu để kết luận Release theo ngưỡng QC. Ghi quyết định và lý do (số box đủ điều kiện, ngưỡng cần) vào `ket-qua/decision.md`, và ghi `Hold` kèm `root_cause` cho lô đó trong `ket-qua/diagnosis.json` (hoặc `verdict_revised.json` nếu đổi sau phản biện).
