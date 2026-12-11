# Báo cáo lỗi model · Nhóm T045

## 1. Tóm tắt

Trong 6 lô pre-label, nhóm xác định 4 lô có lỗi lặp trên cả lô:

| Lô | Kiểu lỗi | Biểu hiện |
| --- | --- | --- |
| `lo6` | `L-Z` | Đáy box cao hơn mặt đất +0,52 m (Car) / +0,56 m (Cyclist); 70 % box dính E2 |
| `lo4` | `L-SIZE` | Car co nhỏ khoảng 0,86 lần ở cả 3 chiều; 0 % Car nằm trong Bảng 4.3 |
| `lo1` | `L-XY` | Nhiều Car cùng frame lệch tâm cùng hướng, khoảng (−0,4; +0,3) m |
| `lo3` | `L-YAW` (nghi ngờ) | 41 % cặp Cyclist–Car ngược hướng, cần xác nhận thêm trên camera |

`lo2` và `lo5` không có lỗi cả lô, chỉ có lỗi lẻ: `lo2` có Car đảo hướng (E1) và Bus quá ngắn (E3); `lo5` có box ma (E6) với `pp_score` thấp. Ngoài ra, model gần như không ra Bus/Truck ở 5/6 lô (E5, xem [TK-2](tickets/TK-2.md)). Các lô lỗi đã được sửa (`dz` cho `lo6`, sửa tay trên CVAT cho `lo3`/`lo4`, dịch tâm cho `lo1`, xoá box ma cho `lo5`) và ghi trong [fix_log.csv](fix_log.csv).

## 2. Lỗi theo class × khoảng cách × batch

Ô = số box bị script cảnh báo / tổng box trong khoảng đó (2 mã nhiều nhất trong ngoặc). Chỉ tính box trong bán kính 50 m, trên pre-label gốc.

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 10/29 (E2:9, E6:2) | 22/55 (E2:18, E6:6) | 24/57 (E2:23, E6:4) | `flags.csv` + `data/lo1/prelabel.json` |
| lo1 | Cyclist | 7/9 (E2:7) | 23/35 (E2:21, E6:2) | 8/25 (E2:7, E6:2) | như trên |
| lo1 | Pedestrian | 0/1 | 2/3 (E2:2, E3:1) | 4/5 (E2:3, E6:1) | như trên |
| lo2 | Car | 1/17 (E2:1) | 3/17 (E2:3) | 4/27 (E2:3, E3:1) | `flags.csv` + `data/lo2/prelabel.json` |
| lo2 | Cyclist | 0/3 | 5/16 (E2:4, E3:4) | 4/11 (E3:4, E2:1) | như trên |
| lo2 | Pedestrian | 1/3 (E2:1) | 0/5 | 1/5 (E2:1, E6:1) | như trên |
| lo2 | Truck | 0/3 | 1/3 (E2:1) | 0/2 | như trên |
| lo2 | Bus | – | – | 1/2 (E3:1) | như trên |
| lo3 | Car | 4/31 (E2:3, E3:1) | 6/43 (E2:5, E6:2) | 23/64 (E2:22, E6:2) | `flags.csv` + `data/lo3/prelabel.json` |
| lo3 | Cyclist | 4/9 (E2:4) | 5/15 (E2:5) | 6/14 (E2:6) | như trên |
| lo3 | Pedestrian | – | 1/3 (E2:1) | 2/4 (E2:1, E3:1) | như trên |
| lo4 | Car | **17/28 (E3:15, E2:10)** | **24/51 (E3:18, E2:14)** | **24/56 (E3:15, E2:12)** | `flags.csv` + `data/lo4/prelabel.json` |
| lo4 | Cyclist | 3/4 (E2:3) | 10/16 (E2:10) | 1/10 (E2:1) | như trên |
| lo4 | Pedestrian | – | 0/2 | 2/3 (E2:2, E3:1) | như trên |
| lo5 | Car | 8/29 (E2:8) | 17/36 (E2:13, E6:8) | 16/58 (E2:15, E6:2) | `flags.csv` + `data/lo5/prelabel.json` |
| lo5 | Cyclist | 3/4 (E2:3) | 9/24 (E2:9) | 6/21 (E2:6) | như trên |
| lo5 | Pedestrian | 2/2 (E2:2, E3:1) | 3/6 (E2:3, E3:1) | 2/2 (E2:2, E3:1) | như trên |
| lo6 | Car | **29/32 (E2:29, E6:1)** | **32/51 (E2:32, E6:3)** | **32/45 (E2:30, E6:4)** | `flags.csv` + `data/lo6/prelabel.json` |
| lo6 | Cyclist | **9/9 (E2:9)** | **25/31 (E2:25)** | 6/19 (E2:6) | như trên |
| lo6 | Pedestrian | – | 2/3 (E2:2) | 2/2 (E2:2) | như trên |

Nhận xét:

- **lo6:** E2 phủ mọi khoảng cách, nặng nhất ở gần (29/32 Car < 15 m), đúng dạng lỗi độ cao cả lô chứ không phải nhiễu ở xa.
- **lo4:** E3 trên Car xuất hiện đều ở cả 3 khoảng (15–18 box mỗi khoảng), đúng dạng lỗi co giãn cả lô; các lô khác gần như không có E3 trên Car.
- **lo5:** E6 (box ma) tập trung ở 15–30 m (8/36 Car).
- **E2 nền:** ở các lô không bị `L-Z`, tỉ lệ E2 vẫn khoảng 25–41 % (`batch_report.json`), nên E2 lẻ không đủ để kết luận lỗi cả lô.

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | Quy trình: tâm box bị dịch cùng một hướng trên nhiều box | `audit_log.csv` lo1 (P2): 3 Car ở `s01f29` lệch tâm (−0,52; +0,43), (−0,57; +0,18), (−0,84; +0,26) m; 8 Car cùng frame lệch cùng hướng khoảng (−0,4; +0,3) m |
| lo2 | Model: lỗi lẻ, không phải lỗi cả lô | 3 Car ở `s01f44` đảo hướng khoảng 167–181° (E1); 1 Bus dài 6,35 m (quá ngắn, E3); trung vị Car 4,39 × 1,83 × 1,56 m sát chuẩn README |
| lo3 | Model (nghi ngờ): Cyclist ngược hướng so với dòng xe | `batch_report.json`: 7/17 cặp Cyclist–Car trong 8 m lệch > 135° (0,41), lô khác 0,26–0,37; 3 box Cyclist mở ở vòng 2 lệch 170–177°, chưa đủ 2 lần xác nhận trên camera |
| lo4 | Quy trình / model: kích thước Car bị co nhỏ cả lô | Trung vị Car 3,54 × 1,49 × 1,27 m so với 3,99–4,12 × 1,72–1,74 × 1,49–1,50 m ở lô khác; Car trong Bảng 4.3 = 0,00; tỉ lệ E3 = 0,288 (lô khác ≤ 0,016); 2/3 box mở ở vòng 2 xác nhận co nhỏ |
| lo5 | Model: box ma điểm tin cậy thấp, bỏ sót xe cỡ lớn | [TK-1](tickets/TK-1.md): box ma có `pp_score` 0,19–0,31, < 5 điểm LiDAR; [TK-2](tickets/TK-2.md): không có box Bus dù LiDAR và camera thấy xe buýt ở `s01f18` |
| lo6 | Cảm biến / quy trình: lệch trục z cả lô | [TK-3](tickets/TK-3.md): đáy box cao hơn mặt đất +0,518 m (Car), +0,555 m (Cyclist), +0,873 m (Pedestrian); E2 = 0,703; mọi class cùng lệch một lượng, nên nghi offset độ cao hoặc phép đổi hệ toạ độ z |

## 4. So với Day 24

- **Day 24 (người gán):** lỗi thường rải rác theo từng box và phụ thuộc người thao tác. Hai điểm yếu nổi bật của nhóm ở Day 24 cần đối chiếu *(nhóm soát lại đúng số liệu từ báo cáo Day 24 của mình nếu có lệch nhỏ)*:
  1. **Lệch hướng đầu–đuôi (`E1`) và kích thước/đáy box (`E2`/`E3`) trên xe ở xa hoặc bị che khuất (`> 30 m`)** khi chỉ nhìn point cloud thưa mà chưa đối chiếu đủ 7 góc camera.
  2. **Bỏ sót vật thể (`E5`) hoặc vẽ dư kích thước ở class ít gặp (`Bus`/`Truck`/`Cyclist` bị che một phần)** — thể hiện lặp lại ở Day 25 khi sửa tay `lo4` vẽ 6 box `Bus` rộng trung vị `3,56 m` vượt trần Bảng 4.3 (`3,1 m`) và ở `lo3` vòng 3 sửa `Cyclist pp_id 661` bị rộng `1,27 m`, chìm đáy `-1,98 m`.
- **Day 25 (pre-label model):** khác biệt lớn nhất là xuất hiện **lỗi hệ thống trên cả lô** (cùng một phép biến đổi lặp lại trên toàn bộ class: dịch trục `z` `+0,52 m` ở `lo6`, co nhỏ `Car` `~0,86×` ở `lo4`, dịch tâm `XY` ở `lo1`) nên sửa nhanh và đều hơn bằng một tham số hàng loạt (`fix_lot.py`), cộng thêm lỗi hệ thống của model là bỏ sót hoàn toàn `Bus`/`Truck` ở 5/6 lô (`0/947` box, xem [TK-2](tickets/TK-2.md)) và sinh box ma `E6` ở `pp_score < 0,30` (xem [TK-1](tickets/TK-1.md)).
- **Kiểu lỗi giống nhau giữa hai ngày:** đảo hướng đầu–đuôi (`E1`), bỏ sót vật bị che/xe cỡ lớn (`E5`), và nhầm vật tĩnh như gốc cây/hàng rào thành vật thể (`E6`). Với các lỗi này, cả người lẫn model đều bắt buộc phải đối chiếu ảnh camera để quyết định.

## 5. Chưa xem

- **`lo3`:** chưa đủ 2 lần xác minh `L-YAW` trên ảnh camera cho `Cyclist`; mẫu QC rút theo seed `T045` có `0/11` box `Cyclist`, đồng thời vòng 3 P4 mới đạt `1/2` box (`pp_id 661` còn lỗi) → tạm chọn `Hold`.
- **`lo1`:** bản `lo1_fixed.json` mới sửa tay frame `s01f29`, 5 frame còn lại chưa dịch tâm (vòng 3 P3 và QC `5/9` `E7` đã xác nhận) → chọn `Rework`.
- **`lo4`:** vòng 3 P5 và QC phát hiện `Bus` vẽ mới vượt Bảng 4.3 (`2/2` `Bus` trong QC dính `E3`), cần rà soát lại phần sửa tay trên CVAT trước khi Release → tạm chọn `Hold`.
- **Kiểm tra camera cho 60 box QC:** phần QC đã đo đầy đủ hình học/LiDAR cho 60/60 box trên bản `_fixed.json` cuối cùng, nhưng các lỗi phụ thuộc góc nhìn ảnh (`E1` hướng đầu–đuôi và `E8` trạng thái bị che) trên một số box xa `> 30 m` chưa xem hết từng ảnh camera.
- **Bus và Truck:** chỉ `lo2` có trên pre-label gốc (`n < 5` trong bán kính 50 m ở `Bus`), nên không kết luận được theo trung vị; chưa đo đủ tỉ lệ bỏ sót `E5` trên cả 6 lô.
- **Pedestrian:** mỗi lô chỉ có `3–10` box, trung vị dễ nhiễu; box ngoài bán kính `50 m` không xét theo quy định của đề.
