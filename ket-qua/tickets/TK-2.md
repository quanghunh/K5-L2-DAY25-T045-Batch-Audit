# TK-2 · Model bỏ sót hoàn toàn class Bus và Truck (E5) trên lo5 và các lô PointPillars

- **Mã:** TK-2
- **Batch:** lo5
- **Mức:** nang (nặng)
- **Trạng thái:** mở (Coach ghi: tiếp nhận / cần thêm bằng chứng / từ chối)
- **Kiểu:** E5
- **Hiện tượng:** Model dự đoán `0` box `Bus` và `0` box `Truck` trên toàn bộ `lo5` (`182` box, `6` frame) cũng như toàn bộ 4 lô PointPillars còn lại (`lo1, lo3, lo4, lo6`; tổng `0/947` box), dù cảnh thật có xe buýt lớn ngay tầm gần.
- **Bằng chứng:** Thống kê `check_setup.py --data data --counts` (`lo1, lo3, lo4, lo5, lo6` đều có `0` Bus, `0` Truck; đối chiếu `lo2` có `4` Bus và `11` Truck); quan sát camera `cam01` và đám mây điểm LiDAR tại `lo5` frame `s01f18` thấy một xe buýt xanh–trắng kích thước lớn chạy ngay phía trước bên trái (`x ≈ 18–26 m, y ≈ +4 m`, mật độ điểm LiDAR rất dày hình chữ L) nhưng hoàn toàn không có box nào được dự đoán.
- **Ví dụ:** `lo5`, frame `s01f18` (khu vực `x ≈ 18–26 m, y ≈ +4 m`, thiếu box `Bus` ngay phía trước xe trắng `p26`, `pp_id=77`).
- **Tác động:** Ảnh hưởng toàn bộ class `Bus` và `Truck` trên 5/6 lô (`lo1, lo3, lo4, lo5, lo6`); nếu Release không kèm cảnh báo hoặc không bổ sung gán nhãn cho xe cỡ lớn, người gán phải vẽ mới toàn bộ (`công = 1,0/box`) và hệ thống bỏ sót phương tiện nguy hiểm nhất trên đường.
- **Đề nghị:** Kiểm tra lại danh sách class/anchor và trọng số huấn luyện cho `Bus`, `Truck` trong cấu hình PointPillars (đặc biệt kích thước anchor dài `10–18,5 m` cho `Bus` theo Bảng 4.3) và bổ sung dữ liệu huấn luyện có xe buýt/xe tải.
- **Đã làm:** Không sửa hàng loạt trên `lo5` vì không thể tự sinh box bị thiếu bằng phép biến đổi hình học (`fix_lot.py`); ghi nhận lỗi hệ thống của model để chuyển đội model và tổng hợp trong `ket-qua/model_defect_report.md`.
