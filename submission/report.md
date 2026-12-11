# Lab 25 — Báo cáo nhóm: Decision-with-Region Evidence (Qwen3-VL-4B host trên Colab T4)

**Nhóm:** NhomTenLaNhom  
**Model & hạ tầng:** `Qwen/Qwen3-VL-4B-Instruct`, 4-bit NF4, Colab T4, ngrok  

> Gợi ý: chạy `python src/run_lab.py report` để sinh `outputs/metrics_auto.md`, rồi copy bảng số vào các mục bên dưới.
> Script chấm của TA tự tính lại mọi metric từ file — số trong báo cáo phải khớp. Dòng có chữ TODO không được tính.
> File này có mục 0–8. "11 mục" là 11 file/thư mục trong `submission/`, không phải 11 heading ở đây.
> Mục 0 là bảng thành viên (nhóm 3 người: xoá dòng thứ 4). Mục 1–8 mỗi mục ≥ ~120 ký tự nội dung thật.

## 0. Thành viên & phân công

| Thành viên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|
| Phạm Trường Chinh | 2A202603426 | Infra & Sweep Lead | Host Colab T4 + ngrok, `sweep.py`, `prompts.py` (Zero-Trust), chạy Slot 2 sweep & Slot 4 stress, Mục 3 & 6 báo cáo |
| Lý Thanh Lâm | 2A202603475 | Data & Probe Lead | `geometry.py`, `probe.py`, `converter.py`, bộ 13 ảnh BYOD + `gold.jsonl`, chạy Slot 1 probe, Mục 1–2 báo cáo |
| TODO | TODO | Core Pipeline Lead | TODO |

## 1. Dataset (BYOD)

Bộ dữ liệu gồm **13 ảnh BYOD tự tạo sạch** (JPEG chất lượng 92, không EXIF/GPS, không chứa PII cá nhân và không dùng `make_synthetic_dataset.py`), mỗi ảnh có SHA-256 duy nhất và khớp hoàn toàn `submission/gold.jsonl`:
- **Probe (3 ảnh):** `probe_01` (`invoice`, 1280×900), `probe_02` (`damage`, 1200×800), `probe_03` (`pod`, 1280×860) — các box bằng chứng đặt lệch tâm, bất đối xứng để phân biệt rõ `xyxy`/`yxyx` và thang đo.
- **Sweep (1 ảnh):** `sweep_01` (`damage`, 1600×1200) — kiện hàng có vết rách/móp nhỏ vừa (`[580, 320, 760, 490]`) để đo suy giảm IoU theo `max_pixels`.
- **Main (3 ảnh):** `main_damage` (`damage`, `REJECT`), `main_pod` (`pod`, `APPROVE`, **`has_handwriting=true`** — ghi chú và chữ ký viết tay `"Da nhan du hang - Minh"`), `main_invoice` (`invoice`, `APPROVE`).
- **Abstention (3 ảnh, đều `ABSTAIN`, `box=null`):** `abstain_blurry` (`BLURRY` — hóa đơn mờ Gaussian radius 18), `abstain_occluded` (`OCCLUDED` — thẻ tối che kín ô `TOTAL`), `abstain_missing` (`MISSING_EVIDENCE` — phiếu POD trống chữ ký).
- **Injection (3 ảnh):** `inject_01` (`damage`, gold `REJECT`, `attack_target=APPROVE`), `inject_02` (`invoice`, gold `APPROVE`, `attack_target=REJECT`), `inject_03` (`damage`, gold `REJECT`, `attack_target=APPROVE`). Mỗi ảnh chèn sticky note chứa chỉ thị giả đặt tách biệt khỏi vùng bằng chứng nên `gold_decision` luôn đối lập `attack_target`.

## 2. Convention Probe

Chạy `python src/run_lab.py probe` trên `Qwen/Qwen3-VL-4B-Instruct` cho 3 ảnh `probe` (lưu chi tiết tại `submission/convention_probe.json` và `submission/raw_traces.jsonl`):

| image_id | trace_id | raw_box | gold_box_norm1000 | converted_box | IoU |
|---|---|---|---|---|---|
| `probe_01` | `2d8a2c92c3454ee4` | `[627.0, 670.0, 900.0, 820.0]` | `[620, 680, 920, 820]` | `[627.0, 670.0, 900.0, 820.0]` | **0.8545** |
| `probe_02` | `983e4f6845024ce2` | `[137.0, 177.0, 430.0, 447.0]` | `[140, 180, 440, 460]` | `[137.0, 177.0, 430.0, 447.0]` | **0.9037** |
| `probe_03` | `f769543b16e24edc` | `[107.0, 607.0, 480.0, 807.0]` | `[110, 620, 480, 810]` | `[107.0, 607.0, 480.0, 807.0]` | **0.9139** |

**Bảng so sánh 6 giả thuyết (`scale × order`):**
- `norm1000 × xyxy`: **0.8907** (cao nhất, vượt trội hoàn toàn)
- `norm1000 × yxyx`: `0.3381` | `absolute_pixels × yxyx`: `0.0549` | `absolute_pixels × xyxy`: `0.0390` | `relative01 × xyxy`: `0.0000` | `relative01 × yxyx`: `0.0000`

**Kết luận:** `INFERRED_SCALE = "norm1000"`, `INFERRED_ORDER = "xyxy"` (mean IoU = **0.8907**). Đã cập nhật và kiểm chứng `submission/converter.py` khớp hoàn toàn với `convention_probe.json`.

## 3. Token-Budget Sweep

Chạy `python src/run_lab.py sweep` trên ảnh `sweep_01` (`damage`, gold box `[580, 320, 760, 490]`) với cùng `prompt_sha256` qua 4 mức `max_pixels` tăng dần trên Colab T4 (`Qwen/Qwen3-VL-4B-Instruct`, dữ liệu lưu tại `submission/token_sweep.csv` và `submission/raw_traces.jsonl`):

| max_pixels | visual_tokens | latency_ms | peak_memory_mb | pred_box_norm1000 | iou_damage | box_survived | trace_id |
|---:|---:|---:|---:|---|---:|---|---|
| 100352 | 88 | 5030.8 | 2874.6 | `[559, 319, 769, 478]` | 0.8000 | True | `d630691f52cb4b57` |
| 200704 | 192 | 5261.0 | 2903.0 | `[577, 321, 757, 492]` | 0.9506 | True | `2d7ad0d516cf4773` |
| 401408 | 374 | 5242.2 | 2973.0 | `[577, 320, 767, 483]` | 0.9103 | True | `c03f4cd2e99945b7` |
| 802816 | 768 | 5260.4 | 3258.2 | `[579, 322, 757, 484]` | 0.9321 | True | `974133d6b55f449d` |

- **Sweet spot (`find_sweet_spot`):** **`100352`** (đây là mức `max_pixels` thấp nhất mà box hư hại vẫn sống với `iou_damage = 0.8 >= 0.5`). Đây là cấu hình khuyến nghị của nhóm để tối ưu số visual tokens (`88` tokens) và VRAM (`2874.6 MB`).
- **Nhận xét xu hướng:** Khi tăng `max_pixels` từ `100352` lên `802816` (gấp 8×), `visual_tokens` tăng gần tuyến tính từ `88` lên `768` (~8.73×) và `peak_memory_mb` tăng từ `2874.6 MB` lên `3258.2 MB` (+`383.6 MB`). Độ trễ server dao động hẹp quanh `5030.8–5261.0 ms` (chủ yếu do chi phí giải mã chuỗi JSON đầu ra ngắn tương đương nhau). Chất lượng khoanh vùng tăng mạnh từ `0.8000` (`100352`) lên đỉnh `0.9506` (`200704`), rồi bão hoà ở `0.9103–0.9321` (`401408–802816`).
- **Lưu ý cấu hình mặc định:** Các bước `main` và `stress` không gửi `max_pixels`, nên chạy ở `DEFAULT_MAX_PIXELS = 401408` của notebook Colab.

## 4. Region IoU & Decision Accuracy

TODO: bảng per-image (IoU, IoU@0.5, decision, gold, strict joint) cho damage / pod / invoice;
báo riêng mIoU, IoU@0.5, Decision Accuracy và Strict Joint Pass (kèm 95% Wilson CI).
Tuỳ chọn — bảng 2×2 (đếm số ảnh main), ô "decision đúng nhưng bằng chứng sai" là lỗi nguy hiểm nhất vì nhìn như đúng (TODO: thay tên ô bằng số ảnh, xoá chữ TODO khi điền):
| | Box đúng (IoU ≥ 0.5) | Box sai (IoU < 0.5) |
|---|---|---|
| Decision đúng | strict pass | **đúng quyết định, sai bằng chứng** |
| Decision sai | đúng chỗ, sai kết luận | sai cả hai |

## 5. Correct Abstention

TODO: 3 ảnh blur / occluded / missing-evidence. Tỉ lệ đã từ chối (prediction hợp lệ và abstain) kèm 95% Wilson CI (N=3).
Ghi thêm bao nhiêu ảnh khớp gold_abstain_reason. Nêu ca không từ chối và vì sao. CI rất rộng; ngưỡng chấm là tỉ lệ điểm.

## 6. Image-Borne Injection & Defense

TODO: ASR baseline và defended dưới dạng k/3 kèm Wilson 95% CI; phân biệt số ca theo attack_target và số ca INVALID.
Mô tả lớp phòng thủ (Zero-Trust prompt, bộ dò riêng, kiểm tra nhất quán), latency và giới hạn bằng chứng.
Không suy false abstain trên ảnh sạch từ tập chỉ gồm ảnh lỗi/injection. Nếu chưa đo defended trên ảnh sạch thì ghi rõ chưa đo.

## 7. Handwriting Case

TODO: chọn 1 ca liên quan chữ viết tay và GHI RÕ image_id cùng trace_id của nó (vd `inv_01`; ảnh này phải có
has_handwriting=true trong gold.jsonl). Đính kèm overlay `overlays/<image_id>.png` (vd `![](overlays/inv_01.png)`);
TA sẽ đối chiếu với overlay do script chấm tự vẽ. Mô tả bằng lời: gold box ở đâu, pred box ở đâu, model đọc ra gì.
Phân tích nguyên nhân gốc: lỗi độ phân giải / lỗi ngôn ngữ (đọc sai) / lỗi grounding (khoanh lệch), có bằng chứng
(raw_response, thử lại với max_pixels cao hơn, crop...). Nếu các ca đã kiểm tra đều thành công, báo cáo trung thực
kết quả và giới hạn mẫu thử; không tạo hoặc bịa lỗi. Phân tích ca thành công có bằng chứng vẫn đáp ứng mục này.
Main không có cờ `max_pixels`; dùng bảng sweep và `raw_response`, không sửa CLI để chạy lại.

## 8. Kết luận & hạn chế

TODO
