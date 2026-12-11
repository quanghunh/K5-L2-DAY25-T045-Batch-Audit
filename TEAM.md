# TEAM · Day 25

- Mã nhóm: T045
- Lớp: K5-L2A

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân.

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 03214 | Vũ Việt Anh | P1 | T4: vòng 1 đọc báo cáo script lo1, lo2; vòng 2 mở box và sửa lo6 (`--dz -0.53`, `lo6_fixed.json`); vòng 3 xác minh lo5; T6: QC lo5, lo6 |
| 2A202603075 | Nguyễn Xuân Khánh | P2 | T4: vòng 1 đọc báo cáo script lo3; vòng 2 mở box và sửa lo1, lo2 (`lo1_fixed.json`, `lo2_fixed.json`); vòng 3 xác minh lo6; T6: QC lo2 |
| 03122 | Võ Khắc Xuân Nguyên | P3 | T2: `audit_plan.md`; T3: `src/batch_checks.py`, `batch_report.json`, `flags.csv`, `script_note.md`; T4: vòng 1 lo4, vòng 2 sửa lo3 (`lo3_fixed.json`), vòng 3 xác minh lo1, lo2; T6: QC lo1 |
| 03113 | Huỳnh Nhật Quang | P4 | T4: vòng 1 đọc báo cáo script lo5; vòng 2 mở box và sửa lo4 (sửa tay CVAT job 58, `fix_log` lo4); vòng 3 xác minh lo3; T5: `model_defect_report.md`; T6: QC lo3 |
| 03281 | Nguyễn Viết Minh Hoàng | P5 | T4: vòng 1 đọc báo cáo script lo6; vòng 2 mở box và sửa lo5 (xóa 44 box ma, `lo5_fixed.json`); vòng 3 xác minh lo4; T5: phiếu lỗi `TK-1`–`TK-3`; T6: QC lo4, tổng hợp `decision.md`, `diagnosis.json`, `present.pdf` |

## Chia vòng

**Nhóm 3 người**

| Vòng | P1 | P2 | P3 |
| --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5, lo6 |
| 2 · Mở box và sửa | lo5, lo6 | lo1, lo2 | lo3, lo4 |
| 3 · Xác minh sau sửa | lo3, lo4 | lo5, lo6 | lo1, lo2 |

**Nhóm 4 người**

| Vòng | P1 | P2 | P3 | P4 |
| --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3, lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3, lo4 |

**Nhóm 5 người**

| Vòng | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | P3 (Võ Khắc Xuân Nguyên) & P5 (Nguyễn Viết Minh Hoàng) |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | P3 (Võ Khắc Xuân Nguyên) & P1 |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | P4 (Huỳnh Nhật Quang) & P5 (Nguyễn Viết Minh Hoàng) |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | P4 (Huỳnh Nhật Quang) & cả nhóm (P1–P5 chia theo lô) |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide | P5 (Nguyễn Viết Minh Hoàng) |

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.
