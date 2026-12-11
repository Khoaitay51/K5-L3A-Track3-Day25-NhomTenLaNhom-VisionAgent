# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** NhomTenLaNhom
- **Level/lớp:** L3A
- **Link repo nhóm:** https://github.com/Khoaitay51/K5-L3A-Track3-Day25-NhomTenLaNhom-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | TODO | TODO | Infra & Sweep Lead | TODO |
| 2 | Lý Thanh Lâm | 2A202603475 | Data & Probe Lead | `geometry.py`, `probe.py`, `converter.py`, bộ 13 ảnh BYOD + `gold.jsonl`, chạy Slot 1 probe, Mục 1–2 báo cáo |
| 3 | TODO | TODO | Core Pipeline Lead | TODO |

Nhóm 3 người: xoá dòng 4 ở đây, trong `submission/group_info.json` và trong mục 0 của `submission/report.md`. Chia phần Stress Test & QA cho 3 người và ghi rõ trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## LyThanhLam-2A202603475

- Vai trò: Data & Probe Lead (Agent 2)
- Phần đã làm (file / commit): `src/lab25/geometry.py`, `src/lab25/probe.py`, `submission/converter.py`, 13 ảnh BYOD (`submission/images/**`), `submission/gold.jsonl`, chạy Slot 1 `probe` (`submission/convention_probe.json`, `submission/raw_traces.jsonl`), Mục 1 & 2 trong `submission/report.md`.
- Điều đã hiểu được: Quy chuẩn tọa độ `norm1000` / `xyxy` của Qwen3-VL-4B qua thực nghiệm convention probe (mean IoU = 0.8907), kiểm định tính nhất quán box/abstain và Wilson 95% CI.
- Khó khăn và cách xử lý: Chuẩn hóa đầy đủ SHA-256, kích thước ảnh, xóa EXIF và kiểm soát chặt schema 5 split bằng `run_lab.py check` và `pytest` trước khi chạy model.
