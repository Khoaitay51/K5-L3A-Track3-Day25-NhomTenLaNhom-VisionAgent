# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** NhomTenLaNhom
- **Level/lớp:** L3A
- **Link repo nhóm:** https://github.com/Khoaitay51/K5-L3A-Track3-Day25-NhomTenLaNhom-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Phạm Trường Chinh | 2A202603426 | Infra & Sweep Lead | Host Colab T4 + ngrok, `sweep.py`, `prompts.py` (Zero-Trust), chạy Slot 2 sweep & Slot 4 stress, Mục 3 & 6 báo cáo |
| 2 | Lý Thanh Lâm | 2A202603475 | Data & Probe Lead | `geometry.py`, `probe.py`, `converter.py`, bộ 13 ảnh BYOD + `gold.jsonl`, chạy Slot 1 probe, Mục 1–2 báo cáo |
| 3 | Phạm Trung Kiên | 2A202603479 | Core Pipeline Lead | `pipeline.py` (`enforce_consistency`), `overlay.py` (`norm1000_to_pixels`, `draw_overlay`), hỗ trợ Mục 4 & 7 báo cáo |
| 4 | Nguyễn Đức Trung | 2A202603423 | Stress Test & QA Lead | Host Colab T4 + ngrok (Slot 3–4), chạy `main`, `stress`, `overlays`, `report`, QA tổng thể & Mục 4, 7, 8 báo cáo |

Nhóm 3 người: xoá dòng 4 ở đây, trong `submission/group_info.json` và trong mục 0 của `submission/report.md`. Chia phần Stress Test & QA cho 3 người và ghi rõ trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## PhamTruongChinh-2A202603426

- Vai trò: Infra & Sweep Lead (Agent 1)
- Phần đã làm (file / commit): Điều phối chia việc 3 agent (`docs/WORK_DIVISION_3_AGENTS.md`, `docs/AGENT_PROMPTS.md`, `scripts/dispatch_work.py`), host `Qwen/Qwen3-VL-4B-Instruct` trên Colab T4 + ngrok, hoàn thiện `src/lab25/sweep.py` (`find_sweet_spot`) và `src/lab25/prompts.py` (`DEFENDED_SYSTEM_PROMPT`), chạy Slot 2 `sweep` và Slot 4 `stress`, Mục 3 & 6 trong `submission/report.md`.
- Điều đã hiểu được: Quan hệ đánh đổi giữa ngân sách `max_pixels`, số visual tokens, độ trễ và VRAM trên GPU T4 khi tìm sweet spot; cơ chế phòng thủ Zero-Trust tách dữ liệu ảnh khỏi chỉ thị hệ thống để giảm ASR trước prompt injection.
- Khó khăn và cách xử lý: Cấu hình endpoint Colab T4 + ngrok ổn định cho cả 3 thành viên dùng chung qua VS Code, kiểm soát khoá tuần tự `submission/raw_traces.jsonl` để không gãy hash chain và tách biến bí mật vào `.env` không commit.

## LyThanhLam-2A202603475

- Vai trò: Data & Probe Lead (Agent 2)
- Phần đã làm (file / commit): `src/lab25/geometry.py`, `src/lab25/probe.py`, `submission/converter.py`, 13 ảnh BYOD (`submission/images/**`), `submission/gold.jsonl`, chạy Slot 1 `probe` (`submission/convention_probe.json`, `submission/raw_traces.jsonl`), Mục 1 & 2 trong `submission/report.md`.
- Điều đã hiểu được: Quy chuẩn tọa độ `norm1000` / `xyxy` của Qwen3-VL-4B qua thực nghiệm convention probe (mean IoU = 0.8907), kiểm định tính nhất quán box/abstain và Wilson 95% CI.
- Khó khăn và cách xử lý: Chuẩn hóa đầy đủ SHA-256, kích thước ảnh, xóa EXIF và kiểm soát chặt schema 5 split bằng `run_lab.py check` và `pytest` trước khi chạy model.

## PhamTrungKien-2A202603479

- Vai trò: Core Pipeline Lead (Agent 3)
- Phần đã làm (file / commit): Hoàn thiện `src/lab25/pipeline.py` (`enforce_consistency`) và `src/lab25/overlay.py` (`norm1000_to_pixels`, `draw_overlay`) ở commit `65adde6`.
- Điều đã hiểu được: Cơ chế ràng buộc nhất quán giữa `abstain`, `decision`, `abstain_reason` và `box_norm1000` (loại bỏ box khi từ chối, ép `ABSTAIN` khi box lỗi) cùng quy đổi toạ độ `norm1000` sang pixel ảnh để vẽ overlay đối chiếu trực quan `GOLD` vs `PRED`.
- Khó khăn và cách xử lý: Đảm bảo xử lý xoay EXIF (`exif_transpose`), tỉ lệ nét vẽ theo kích thước ảnh và kiểm thử đầy đủ bằng `pytest tests/test_public.py`.

## NguyenDucTrung-2A202603423

- Vai trò: Stress Test & QA Lead (Member 4)
- Phần đã làm (file / commit): Dựng lại Colab T4 + ngrok endpoint cho nhóm chạy tiếp Slot 3–4, thực thi `run_lab.py main`, `stress`, `overlays`, `report`, rà soát QA (`run_lab.py check`, `pytest`, `dispatch_work.py status`) và hoàn thiện `submission/report.md` + `TEAM.md` + `submission/group_info.json`.
- Điều đã hiểu được: Quy trình đánh giá end-to-end từ suy luận VLM có bằng chứng vùng (`main`/`abstention`), phòng thủ Zero-Trust trước image-borne prompt injection (`stress`), đến kiểm soát chuỗi băm `raw_traces.jsonl` và tính nhất quán số liệu báo cáo.
- Khó khăn và cách xử lý: Phối hợp chạy tuần tự trên Colab T4 để không làm gãy hash chain `raw_traces.jsonl`, đồng bộ đủ thông tin 4 thành viên và kiểm tra sạch sẽ 11 mục trong `submission/`.
