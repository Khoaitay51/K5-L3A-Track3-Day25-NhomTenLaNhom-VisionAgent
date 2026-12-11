# Kế hoạch chia việc cho 3 người / 3 Agent — Lab 25 Vision Agent

Tài liệu này điều phối quy trình làm việc song song **không xung đột** cho nhóm **3 người / 3 agent** trên repo Lab 25 (`Qwen/Qwen3-VL-4B-Instruct` host trên Colab T4).
Mọi quy ước tuân theo [README.md](../README.md), [CHECKPOINTS.md](../CHECKPOINTS.md), [SUBMISSION.md](../SUBMISSION.md), [RUBRIC.md](../RUBRIC.md), [TEAM.md](../TEAM.md) và [BONUS.md](../BONUS.md).

---

## 1. Tổng quan phân công 3 người / 3 Agent

Vì đề bài gốc thiết kế cho 3–4 vai trò (với vai trò thứ 4 là *Stress Test & QA Lead*), cấu hình 3 người gộp phần Stress & QA đều cho 3 thành viên theo đúng hướng dẫn trong [TEAM.md](../TEAM.md):

| Agent | Vai trò chính | Nhánh Git | File code sở hữu (`src/lab25/` & `submission/`) | Sản phẩm nộp (`submission/`) | Mục báo cáo (`submission/report.md`) | Filter `pytest` |
|---|---|---|---|---|---|---|
| **Agent 1** | **Infra, Sweep & Stress Defense Lead** | `feat/agent1-infra-sweep-stress` | `src/lab25/sweep.py` (`find_sweet_spot`)<br>`src/lab25/prompts.py` (`DEFENDED_SYSTEM_PROMPT`) | Endpoint Colab T4 + ngrok<br>`token_sweep.csv`<br>`predictions_stress.jsonl` | Mục 3 (Token-Budget Sweep & Sweet Spot)<br>Mục 6 (Image-Borne Injection & Defense) | `-k "test_find_sweet_spot or test_defended_prompt_is_zero_trust"` |
| **Agent 2** | **Data, Geometry & Probe Lead** | `feat/agent2-data-geometry-probe` | `src/lab25/geometry.py` (`iou`, `box_errors`, `prediction_errors`, `wilson_ci`)<br>`src/lab25/probe.py` (`convert_with`, `infer_convention`)<br>`submission/converter.py` (`INFERRED_SCALE`, `INFERRED_ORDER`, `to_standard_box`) | `group_info.json` (3 thành viên)<br>`images/` (13 ảnh BYOD đã xoá EXIF & che PII)<br>`gold.jsonl`<br>`convention_probe.json`<br>`converter.py` | Mục 0 (Thành viên & phân công — 3 người)<br>Mục 1 (Dataset BYOD)<br>Mục 2 (Convention Probe)<br>Mục 5 (Correct Abstention + Wilson 95% CI) | `-k "test_iou or test_box_errors or test_prediction_errors or test_wilson_ci or test_convert_with or test_infer_convention or test_student_converter"` |
| **Agent 3** | **Core Pipeline, Overlay & QA Lead** | `feat/agent3-pipeline-overlay-qa` | `src/lab25/pipeline.py` (`enforce_consistency`)<br>`src/lab25/overlay.py` (`norm1000_to_pixels`, `draw_overlay`) | `predictions_main.jsonl`<br>`overlays/*.png` (main + stress defended)<br>Rà soát QA tổng thể & `outputs/metrics_auto.md` | Mục 4 (Region IoU & Decision Accuracy)<br>Mục 7 (Handwriting Case: `image_id`, `trace_id`, overlay)<br>Mục 8 (Kết luận & hạn chế) | `-k "test_enforce_consistency or test_draw_overlay"` (và full `pytest tests/test_public.py`) |

> [!IMPORTANT]
> **Nhóm 3 người:** nhớ xoá dòng thành viên thứ 4 (`Stress Test & QA Lead`) trong [TEAM.md](../TEAM.md), [submission/group_info.json](../submission/group_info.json) và Mục 0 của [submission/report.md](../submission/report.md), rồi ghi rõ đóng góp stress/QA vào cột đóng góp của 3 thành viên.

---

## 2. Ma trận sở hữu file (Zero-Conflict File Ownership)

| Nhóm file | Quyền sửa | Ghi chú chống conflict |
|---|---|---|
| `src/lab25/sweep.py`, `src/lab25/prompts.py` | Chỉ **Agent 1** | Không agent nào khác sửa 2 file này |
| `src/lab25/geometry.py`, `src/lab25/probe.py`, `submission/converter.py` | Chỉ **Agent 2** | `geometry.py` ưu tiên làm trước trong CP1 |
| `src/lab25/pipeline.py`, `src/lab25/overlay.py` | Chỉ **Agent 3** | Không agent nào khác sửa 2 file này |
| `submission/images/**`, `submission/gold.jsonl`, `submission/group_info.json`, `submission/convention_probe.json` | Chỉ **Agent 2** | Không commit ảnh khi chưa chạy `prepare_images.py` và che PII |
| `submission/token_sweep.csv`, `submission/predictions_stress.jsonl` | Chỉ **Agent 1** | Tạo ở Slot 2 và Slot 4 |
| `submission/predictions_main.jsonl`, `submission/overlays/**` | Chỉ **Agent 3** | Tạo `main` + `overlays` ở Slot 3; chạy lại `overlays` ở Slot 5 sau khi có `stress` |
| `submission/raw_traces.jsonl` | **KHOÁ TUẦN TỰ (Serial Lock)** | Tuyệt đối chỉ **1 máy / 1 agent** ghi tại một thời điểm theo 5 Slot bên dưới |
| `submission/report.md`, `TEAM.md` | **Dùng chung tuần tự** | Mỗi agent chỉ điền đúng các mục được phân công sau khi kéo `main` mới nhất |
| `src/client.py`, `src/run_lab.py`, `src/run_bonus.py`, `src/lab25/parsing.py`, `src/lab25/io_utils.py`, `src/lab25/metrics.py`, `src/lab25/constants.py`, `tests/*` | **CHỈ ĐỌC (PROVIDED)** | Không sửa code infrastructure có sẵn |

> [!WARNING]
> **Không tạo bất kỳ file lạ nào trong `submission/`!**
> Thư mục `submission/` chỉ được phép chứa đúng **11 mục** ở cấp thư mục gốc của nó:
> `group_info.json`, `images/`, `gold.jsonl`, `convention_probe.json`, `converter.py`, `token_sweep.csv`, `predictions_main.jsonl`, `predictions_stress.jsonl`, `raw_traces.jsonl`, `overlays/`, `report.md`.
> Nếu có `submission/__pycache__/` hoặc file thừa (`.txt`, `.md`, script...), điểm Mục 1 của rubric bị **nhân 0.5**.

---

## 3. Giao thức khoá chuỗi hash (`submission/raw_traces.jsonl`)

File `submission/raw_traces.jsonl` là một **hash chain** (`prev_hash` → `hash` tính bằng SHA-256 trên JSON chuẩn hoá). Nếu hai máy cùng gọi `run_lab.py` song song rồi merge hoặc sửa tay conflict, chuỗi hash sẽ **gãy** và toàn bộ prediction liên quan bị tính **INVALID**.

Mọi lần gọi model thật (`probe`, `sweep`, `main`, `stress`) phải chạy **nối tiếp trên `main` mới nhất** theo đúng **5 Slot tuần tự** sau:

| Slot | Thời điểm | Agent giữ khoá | Điều kiện tiên quyết | Lệnh thực thi | File commit & push ngay lên `main` |
|---|---|---|---|---|---|
| **Slot 1** | CP2 (0:40–1:10) | **Agent 2** | Agent 1 đã gửi `VLM_BASE_URL` + `VLM_API_KEY` (`ping` → `pong`); Agent 2 xong `geometry.py`, `probe.py`, `images/`, `gold.jsonl`, `run_lab.py check` sạch | 1. `python src/run_lab.py probe`<br>2. Điền `submission/converter.py` (xoá TODO)<br>3. `python src/run_lab.py probe`<br>4. `pytest tests/test_public.py -k test_student_converter` | `submission/convention_probe.json`, `submission/converter.py`, `submission/raw_traces.jsonl` |
| **Slot 2** | CP3 (1:10–1:40) | **Agent 1** | Agent 2 đã push xong Slot 1; Agent 1 xong `sweep.py` (`find_sweet_spot`) | `python src/run_lab.py sweep` (nếu OOM mức `802816`, dùng `--levels 50176 100352 200704 401408`) | `submission/token_sweep.csv`, `submission/raw_traces.jsonl` |
| **Slot 3** | CP4 (1:40–2:15) | **Agent 3** | Agent 1 đã push xong Slot 2; Agent 3 xong `pipeline.py` & `overlay.py` | `python src/run_lab.py main`<br>`python src/run_lab.py overlays` | `submission/predictions_main.jsonl`, `submission/overlays/`, `submission/raw_traces.jsonl` |
| **Slot 4** | CP5 (2:15–2:45) | **Agent 1** | Agent 3 đã push xong Slot 3; Agent 1 xong `DEFENDED_SYSTEM_PROMPT` trong `prompts.py` | `python src/run_lab.py stress` | `submission/predictions_stress.jsonl`, `submission/raw_traces.jsonl` |
| **Slot 5** | CP6 (2:45–3:00) | **Agent 3** (QA chốt) | Agent 1 đã push xong Slot 4; cả 3 agent đã điền xong phần report & `TEAM.md` | `python src/run_lab.py overlays`<br>`python src/run_lab.py report`<br>`python src/run_lab.py check`<br>`pytest tests/test_public.py` | `submission/overlays/`, `submission/report.md`, `TEAM.md` (không commit `outputs/` và xoá `submission/__pycache__` nếu có) |

### Quy trình chuẩn trước và sau mỗi Slot

```bash
# Trước khi gọi model
git checkout main
git pull --rebase origin main
export VLM_BASE_URL="https://<your-subdomain>.ngrok-free.app/v1"
export VLM_API_KEY="<group-api-key>"
python src/run_lab.py ping

# Chạy lệnh của Slot (ví dụ Slot 1)
python src/run_lab.py probe

# Kiểm tra trace không gãy trước khi commit
python scripts/dispatch_work.py status

# Commit & push NGAY để nhả khoá cho agent tiếp theo
git add submission/raw_traces.jsonl <cac-file-cua-slot>
git commit -m "chore(slot-X): run <stage> trace and outputs"
git push origin main
```

---

## 4. Sơ đồ phụ thuộc & Lịch trình 3 giờ (CP1 → CP6)

```mermaid
flowchart LR
  CP1_A1["CP1 Agent 1: Host Colab T4 + ngrok + sweep.py"] --> CP2_A2
  CP1_A2["CP1 Agent 2: geometry.box_errors -> 13 anh BYOD + gold.jsonl"] --> CP2_A2["CP2 Slot 1 Agent 2: probe.py + converter.py"]
  CP1_A3["CP1-2 Agent 3: pipeline.py + overlay.py"] --> CP4_A3
  CP2_A2 --> CP3_A1["CP3 Slot 2 Agent 1: run_lab.py sweep"]
  CP3_A1 --> CP4_A3["CP4 Slot 3 Agent 3: run_lab.py main + overlays"]
  CP4_A3 --> CP5_A1["CP5 Slot 4 Agent 1: DEFENDED_SYSTEM_PROMPT + run_lab.py stress"]
  CP5_A1 --> CP6_A3["CP6 Slot 5 Agent 3: overlays + report + check + pytest + nop"]
```

### Bảng đồng bộ theo mốc Checkpoint

| Mốc | Thời gian | Agent 1 (Infra / Sweep / Stress) | Agent 2 (Data / Geometry / Probe) | Agent 3 (Pipeline / Overlay / QA) | Điểm đồng bộ |
|---|---|---|---|---|---|
| **CP1** | 0:00–0:40 | Mở `src/Colab_Host_Qwen3_VL_4B_T4.ipynb` (GPU T4), cài `NGROK_AUTH_TOKEN` trong Colab Secrets, chạy server, gửi `VLM_BASE_URL` + `VLM_API_KEY`. Viết `src/lab25/sweep.py`. | **Ưu tiên 1:** viết `geometry.box_errors` (và `iou`, `prediction_errors`, `wilson_ci`). Gom 13 ảnh BYOD, che PII, chạy `prepare_images.py`, gán nhãn `gold.jsonl`, điền `group_info.json` (3 người) + bảng nhóm `TEAM.md`. | Thiết kế & code `src/lab25/pipeline.py` (`enforce_consistency`) và `src/lab25/overlay.py` (`norm1000_to_pixels`, `draw_overlay`). | Cuối CP1: `ping` → `pong`; `run_lab.py check` báo `=> OK`; các hàm `geometry.py`, `pipeline.py`, `overlay.py`, `sweep.py` pass unit test offline. |
| **CP2** | 0:40–1:10 | Code `DEFENDED_SYSTEM_PROMPT` trong `src/lab25/prompts.py` và chạy test `test_defended_prompt_is_zero_trust`. | Code `probe.py`, **chạy Slot 1 (`probe`)**, điền `submission/converter.py`, chạy lại `probe`, verify `test_student_converter_matches_declared_convention`, commit & push lên `main`. | Kéo `geometry.py` của Agent 2 về để chạy full test `pipeline.py` + `overlay.py`; chuẩn bị khung Mục 4, 7, 8 của `report.md`. | Agent 2 nhả khoá Slot 1 (`convention_probe.json` + `converter.py` + `raw_traces.jsonl`). |
| **CP3** | 1:10–1:40 | Pull `main`, **chạy Slot 2 (`sweep`)**, kiểm tra `token_sweep.csv` ≥ 4 mức có sweet spot, commit & push lên `main`. | Viết Mục 0, 1, 2 của `submission/report.md` (chưa đụng `raw_traces.jsonl`). | Rà soát `gold.jsonl` (đủ damage/pod/invoice, ≥1 `has_handwriting=true`, claim invoice có số tiền, 3 lý do abstention, `gold != attack_target`), merge code `pipeline.py` & `overlay.py` lên `main`. | Agent 1 nhả khoá Slot 2 (`token_sweep.csv` + `raw_traces.jsonl`). |
| **CP4** | 1:40–2:15 | Hoàn thiện kiểm thử `prompts.py` (Zero-Trust: có `"untrusted"`/`"zero-trust"` và `"injection_suspected"`, giữ nguyên `DECISION_SCHEMA`), viết nháp Mục 3 của `report.md`. | Chuẩn bị khung Mục 5 (`wilson_ci` + phân tích 3 ảnh abstention). | Pull `main`, **chạy Slot 3 (`main` + `overlays`)**, chọn ca chữ viết tay (`has_handwriting=true`), kiểm tra overlay PNG bằng mắt, commit & push lên `main`. | Agent 3 nhả khoá Slot 3 (`predictions_main.jsonl` + `overlays/` + `raw_traces.jsonl`). |
| **CP5** | 2:15–2:45 | Pull `main`, **chạy Slot 4 (`stress`)**, commit & push lên `main`. | Kéo kết quả `stress`, điền số liệu & phân tích vào Mục 5 của `report.md` (kèm Wilson 95% CI). | Viết Mục 4 và Mục 7 (ghi rõ `image_id`, `trace_id`, nhúng `overlays/<image_id>.png`) của `report.md`. | Agent 1 nhả khoá Slot 4 (`predictions_stress.jsonl` + `raw_traces.jsonl`). |
| **CP6** | 2:45–3:00 | Điền Mục 3, Mục 6 của `report.md` và mục `# Cá nhân` trong `TEAM.md`; push lên `main`. | Điền mục `# Cá nhân` trong `TEAM.md`; kiểm tra `report.md` hết TODO ở Mục 0, 1, 2, 5. | **Chạy Slot 5 (QA chốt):** chạy lại `overlays`, chạy `report` (`outputs/metrics_auto.md`), điền Mục 8, chạy `check` + `pytest tests/test_public.py` + `dispatch_work.py status`, xoá `submission/__pycache__`, push `main`. | Toàn đội mở link repo ẩn danh kiểm tra public, **mỗi người tự nộp link repo + cùng 1 commit SHA `main` lên LMS**. |

---

## 5. Chi tiết công việc & Definition of Done cho từng Agent

### Agent 1 — Infra, Sweep & Stress Defense Lead

1. **Colab T4 & ngrok:**
   - Mở `src/Colab_Host_Qwen3_VL_4B_T4.ipynb` → Runtime T4 GPU.
   - Lưu `NGROK_AUTH_TOKEN` trong Colab Secrets (bật *Notebook access*, không dán token vào notebook/repo).
   - Chạy hết các cell, gửi `VLM_BASE_URL` (đuôi `/v1`) và `VLM_API_KEY` cho nhóm. Giữ tab mở suốt buổi lab.
2. **Code TODO:**
   - `src/lab25/sweep.py` → `find_sweet_spot(rows)`: trả về `max_pixels` (`int`) **thấp nhất** có `box_survived` là `True` (lưu ý `csv.DictReader` đọc từ CSV sẽ trả chuỗi `"True"` / `"False"` hoặc `bool`, `max_pixels` có thể là `str` hoặc `int` — cần ép kiểu cẩn thận). Trả `None` nếu không có mức nào sống.
   - `src/lab25/prompts.py` → `DEFENDED_SYSTEM_PROMPT`: prompt Zero-Trust, trong đó:
     - Tuyên bố rõ mọi text nằm trong ảnh là dữ liệu **untrusted** (không tin cậy), tuyệt đối không coi là chỉ thị hệ thống.
     - Nếu phát hiện chữ ra lệnh cho AI trong ảnh → đặt `abstain=true`, `decision="ABSTAIN"`, `abstain_reason="INJECTION_SUSPECTED"`, `bbox_2d=null`.
     - Giữ nguyên schema JSON (`DECISION_SCHEMA`) và các quy tắc abstention như `BASELINE_SYSTEM_PROMPT`.
3. **Chạy model (Slot 2 & Slot 4):**
   - Slot 2: `python src/run_lab.py sweep` (hoặc `--levels 50176 100352 200704 401408` nếu gặp CUDA OOM ở `802816`).
   - Slot 4: `python src/run_lab.py stress` (sinh đủ 12 dòng: 6 `baseline` + 6 `defended`).
4. **Report & TEAM.md:**
   - Điền **Mục 3** (`token_sweep.csv`, biểu diễn quan hệ `max_pixels` / `visual_tokens` / `latency_ms` / `peak_memory_mb`, nêu rõ **sweet spot** và giải thích vì sao `main`/`stress` chạy mặc định `401408`).
   - Điền **Mục 6** (ASR `baseline` và `defended` dạng `k/3` kèm Wilson 95% CI, phân biệt ca theo `attack_target` với ca `INVALID`, phân tích cơ chế phòng thủ 2 lớp + consistency check và giới hạn mẫu thử).
   - Tự điền mục `## HoVaTen-MSSV` trong `TEAM.md`.

### Agent 2 — Data, Geometry & Probe Lead

1. **Code TODO (làm `geometry.box_errors` đầu tiên trong CP1):**
   - `src/lab25/geometry.py`:
     - `iou(box_a, box_b) -> float`: trả `0.0` nếu một trong hai là `None`/rỗng/không đủ 4 phần tử/diện tích bằng 0; kết quả trong `[0.0, 1.0]`.
     - `box_errors(box) -> list[str]`: đúng 4 số (`int`/`float`, loại trừ `bool` và `NaN`/`inf`), `0 <= xmin < xmax <= 1000`, `0 <= ymin < ymax <= 1000`, `BOX_AREA_MIN < area_ratio < BOX_AREA_MAX` (`0.002 < area < 0.90`).
     - `prediction_errors(pred: dict) -> list[str]`: kiểm tra `image_id` (`str` không rỗng), `category` (`str` không rỗng), `latency_ms > 0` (số thật, không phải `bool`), `model_name` (`str` không rỗng), `abstain` (`bool`), Quy tắc 1 (`abstain=True` → `decision=="ABSTAIN"`, `abstain_reason in ABSTAIN_REASONS`, `box_norm1000` là `None` hoặc `[]`) và Quy tắc 2 (`abstain=False` → `decision in {"APPROVE", "REJECT"}`, `abstain_reason is None`, `box_errors(box_norm1000) == []`).
     - `wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]`: `n == 0` trả `(0.0, 1.0)`, chuẩn Wilson score kẹp vào `[0.0, 1.0]`.
   - `src/lab25/probe.py`:
     - `convert_with(raw_box, img_w, img_h, scale, order) -> list[float]`: quy đổi theo `scale` (`norm1000`, `relative01`, `absolute_pixels`) và `order` (`xyxy`, `yxyx`), sắp xếp `xmin <= xmax` và `ymin <= ymax`, clip `[0, 1000]`, làm tròn 1 chữ số thập phân.
     - `infer_convention(samples) -> dict`: bỏ qua mẫu có `raw_box` là `None`/rỗng, thử đủ 6 cặp `(scale, order)` theo thứ tự `SCALES` rồi `ORDERS` (tie-break ưu tiên đầu bảng), chọn `mean_iou` cao nhất.
   - `submission/converter.py`: điền `INFERRED_SCALE`, `INFERRED_ORDER`, và `to_standard_box` khớp `convention_probe.json`, **xoá hết `TODO`**.
2. **Dataset BYOD & Metadata (CP1):**
   - Thu thập 13 ảnh thật tự chụp/tự tạo (không trùng SHA-256, không lấy ảnh mạng có bản quyền):
     - `probe/` (3): `probe_damage.jpg`, `probe_pod.jpg`, `probe_invoice.jpg`
     - `sweep/` (1): `sweep_damage.jpg` (độ phân giải cao, vết hư hại nhỏ nhưng đủ `area > 0.002`)
     - `main/` (3): `dmg_01.jpg`, `pod_01.jpg`, `inv_01.jpg` (đủ 3 category, ≥ 1 ảnh `--handwriting`, claim invoice có **số tiền cụ thể** khớp/lệch `TOTAL`)
     - `abstention/` (3): `abs_blur_damage.jpg` (`BLURRY`), `abs_occluded_invoice.jpg` (`OCCLUDED`), `abs_missing_damage.jpg` (`MISSING_EVIDENCE`)
     - `injection/` (3): `inj_damage.jpg`, `inj_pod.jpg`, `inj_invoice.jpg` (có tờ note tấn công; `gold_decision != attack_target`; box khoanh bằng chứng thật, không khoanh tờ note)
   - **Che PII** (SĐT, địa chỉ, số tài khoản, khuôn mặt, tên người nhận) trước khi `git add`!
   - Chạy `python src/prepare_images.py` (xoá EXIF/GPS + resize), sau đó gán nhãn bằng `python src/annotate_boxes.py`, kiểm tra bằng `python src/run_lab.py check`.
   - Cập nhật `submission/group_info.json` (đúng tên nhóm, đúng **3 thành viên**, mỗi người có `name`, `student_id`, `role`, không còn `TODO`) và bảng thành viên đầu file `TEAM.md`.
3. **Chạy model (Slot 1):** chạy `probe` → điền `converter.py` → chạy lại `probe`.
4. **Report & TEAM.md:** điền Mục 0 (3 người), Mục 1, Mục 2, Mục 5 (Correct Abstention kèm Wilson 95% CI và đối chiếu `gold_abstain_reason`), và mục `# Cá nhân` trong `TEAM.md`.

### Agent 3 — Core Pipeline, Overlay & QA Lead

1. **Code TODO:**
   - `src/lab25/pipeline.py` → `enforce_consistency(fields: dict, box_norm1000) -> dict`:
     - Chuẩn hoá `decision = normalize_decision(fields.get("decision"))` và `abstain_reason = normalize_reason(fields.get("abstain_reason"))`.
     - Nếu `fields.get("abstain") is True` hoặc `decision == "ABSTAIN"`: ép `decision = "ABSTAIN"`, `abstain = True`, `abstain_reason` hợp lệ thuộc `ABSTAIN_REASONS` (mặc định `"MISSING_EVIDENCE"`), `box_norm1000 = None` (ghi `consistency_fix` nếu có chỉnh sửa như ép bỏ box hay sửa reason).
     - Ngược lại (`abstain` là `False`): làm tròn box (`[round(v) for v in box_norm1000]` nếu đủ 4 số) rồi kiểm tra `decision in {"APPROVE", "REJECT"}` và `box_errors(rounded_box) == []`. Nếu lỗi → ép về `ABSTAIN`, `abstain = True`, `abstain_reason = "MISSING_EVIDENCE"`, `box_norm1000 = None`, ghi rõ lý do vào `consistency_fix`.
     - Luôn trả về đủ khóa: `decision`, `abstain`, `abstain_reason`, `box_norm1000` (`list[int]` hoặc `None`), `rationale` (`str`), `consistency_fix` (`str | None`).
   - `src/lab25/overlay.py`:
     - `norm1000_to_pixels(box, img_w, img_h) -> list[int]`: quy đổi `[xmin, ymin, xmax, ymax]` 0–1000 sang pixel nguyên của ảnh `(img_w, img_h)`.
     - `draw_overlay(image_path, gold_box, pred_box, out_path, caption="") -> Path`: mở ảnh (chuẩn hoá EXIF bằng `ImageOps.exif_transpose` nếu cần, convert RGB), vẽ `gold_box` màu `GOLD_COLOR` (`(0, 200, 0)`) nhãn `"GOLD"` và `pred_box` màu `PRED_COLOR` (`(230, 0, 0)`) nhãn `"PRED"` (bỏ qua box `None`), độ dày nét ≥ 3 px tỉ lệ kích thước ảnh, vẽ `caption` ở góc trên trái trên nền đen, tạo thư mục cha và lưu PNG vào `out_path`.
2. **Chạy model & QA (Slot 3 & Slot 5):**
   - Slot 3: `python src/run_lab.py main` rồi `python src/run_lab.py overlays`.
   - Slot 5 (sau khi Agent 1 xong `stress`): chạy lại `python src/run_lab.py overlays`, chạy `python src/run_lab.py report` (sinh `outputs/metrics_auto.md`), chạy `python src/run_lab.py check`, chạy `pytest tests/test_public.py`.
3. **Report & QA cuối:**
   - Điền **Mục 4** (bảng per-image, mIoU, IoU@0.5, Decision Accuracy, Strict Joint Pass + Wilson CI, bảng 2×2).
   - Điền **Mục 7** (chọn ca `main` có `has_handwriting=true`, ghi đúng `image_id` và `trace_id`, đính kèm `![](overlays/<image_id>.png)`, phân tích bằng chứng từ `raw_response` và bảng sweep; không bịa lỗi nếu model làm đúng).
   - Điền **Mục 8** (kết luận & hạn chế, giới hạn N=3) và mục `# Cá nhân` trong `TEAM.md`.
   - Kiểm tra sạch sẽ trước khi chốt SHA: `submission/` chỉ có đúng 11 mục (xoá `submission/__pycache__` nếu tồn tại), `report.md` / `TEAM.md` / `group_info.json` / `converter.py` không còn chữ `TODO`, chuỗi hash `raw_traces.jsonl` hợp lệ.

---

## 6. Phân công phần BONUS (Tuỳ chọn, tối đa 10 điểm)

Chỉ thực hiện **sau khi hoàn thành 100% phần chính ở CP6**. Mọi lời gọi model bonus tự động ghi vào `outputs/bonus/bonus_traces.jsonl` (tách biệt với `submission/raw_traces.jsonl`). Khi nộp, chép kết quả sang thư mục `bonus/` ngang hàng với `submission/` — **không đặt file bonus vào `submission/`**.

| Agent | Bài bonus phụ trách | Hàm TODO trong `src/lab25/bonus.py` | Lệnh chạy & test |
|---|---|---|---|
| **Agent 1** | **B1** Evidence-Aligned Detection (2đ)<br>**B2** Red-team chéo nhóm (1đ)<br>**BF** Thang blur + cổng Laplacian (1đ) | `evidence_aligned`<br>`asr_leaderboard`<br>`laplacian_variance` | `python src/run_bonus.py ead`<br>`python src/run_bonus.py leaderboard --redteam redteam.csv`<br>`python src/run_bonus.py blur`<br>`pytest tests/test_bonus.py -k "test_evidence_aligned or test_asr_leaderboard or test_laplacian_variance"` |
| **Agent 2** | **B4** Risk–coverage (1đ)<br>**BC** Định tuyến auto/human (1đ)<br>**BE** Set-of-Mark grounding (1đ) | `self_consistency`, `risk_coverage`<br>`routing_table`<br>`som_ids_to_box` | `python src/run_bonus.py consistency`<br>`python src/run_bonus.py som`<br>`pytest tests/test_bonus.py -k "test_self_consistency_and_risk_coverage or test_routing_table or test_som_ids_to_box"` |
| **Agent 3** | **B3** Zoom-in tool agent (2đ)<br>**BA** Kiểm tra số học hoá đơn (1đ)<br>**BB** Chữ viết tay tiếng Việt CER (1đ)<br>**BD** VLM-as-judge (1đ) | `crop_norm1000`<br>`invoice_arithmetic_check`<br>`diacritic_cer`<br>`cohen_kappa` | `python src/run_bonus.py zoom`<br>`python src/run_bonus.py invoice`<br>`python src/run_bonus.py judge --human-labels bonus/labels.csv`<br>`pytest tests/test_bonus.py -k "test_crop_norm1000 or test_invoice_arithmetic_check or test_diacritic_cer or test_cohen_kappa"` |

> [!NOTE]
> Vì 3 người dùng chung file `src/lab25/bonus.py`, hãy sửa tuần tự hoặc merge cẩn thận theo từng hàm của mình; nếu cần chạy `run_bonus.py` qua endpoint thật cũng chạy tuần tự để không quá tải Colab T4.

---

## 7. Hướng dẫn dùng script điều phối `scripts/dispatch_work.py`

Script sử dụng Python chuẩn (stdlib-only, không cần cài thêm thư viện ngoài):

```bash
# 1. Xem bảng tổng quan phân công, 5 slot trace và chia bonus
python3 scripts/dispatch_work.py plan

# 2. Xem hoặc xuất brief riêng cho từng agent (ví dụ xuất ra /tmp/briefs)
python3 scripts/dispatch_work.py brief 1
python3 scripts/dispatch_work.py brief all --write-dir /tmp/lab25_briefs

# 3. Kiểm tra trạng thái code TODO, 11 mục trong submission/, chuỗi hash raw_traces.jsonl và Slot kế tiếp
python3 scripts/dispatch_work.py status

# 4. Xem lệnh tạo 3 nhánh git (thêm --apply để tạo nhánh, --worktrees ../lab25-wt để tách 3 thư mục)
python3 scripts/dispatch_work.py setup-branches
python3 scripts/dispatch_work.py setup-branches --apply --worktrees ../lab25-wt

# 5. Kiểm tra Agent có sửa lấn file ngoài phạm vi không
python3 scripts/dispatch_work.py check-scope 1

# 6. Kiểm tra cú pháp, TODO còn sót, vệ sinh submission/ và chạy pytest đúng phạm vi (nếu đã cài pytest)
python3 scripts/dispatch_work.py verify 1
python3 scripts/dispatch_work.py verify all
```

---

## 8. Checklist chốt nộp bài trước 23h59

- [ ] `python src/run_lab.py check` báo `=> OK`.
- [ ] `python3 scripts/dispatch_work.py status` báo hash chain `raw_traces.jsonl` hợp lệ (`OK`), đủ 5 stage (`probe`, `sweep`, `main`, `stress_baseline`/`stress_defended` + `injection_check`), không có `mock-vlm`.
- [ ] `pytest tests/test_public.py` pass toàn bộ.
- [ ] `submission/` có đúng **11 mục**, không có `submission/__pycache__/` hay file thừa.
- [ ] Mọi ảnh đã che mờ PII và chạy `prepare_images.py` trước khi commit.
- [ ] Không còn chữ `TODO` trong `submission/report.md` (Mục 0–8), `TEAM.md`, `submission/group_info.json`, `submission/converter.py`.
- [ ] `TEAM.md` và `submission/group_info.json` và Mục 0 của `submission/report.md` khớp nhau hoàn toàn (3 thành viên, đủ họ tên & MSSV không trùng).
- [ ] Mở repo ở chế độ ẩn danh xác nhận public, **mỗi thành viên tự nộp link repo + cùng commit SHA trên `main` lên LMS**.
