# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** NhomGiCungDuoc (khớp `group_name` trong `submission/group_info.json`)
- **Level/lớp:** L3B (ghi đúng mã level/lớp do coach công bố, áp dụng cả L3 và L4)
- **Link repo nhóm:** https://github.com/nvcuong96/K5-L3B-Track3-Day25-NhomGiCungDuoc-VisionAgent.git

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Lã Thái Minh | 2A202603756 | Infra & Sweep Lead | Dựng endpoint theo notebook; hoàn thiện `sweep.py`, prompt phòng thủ và chạy token sweep (`78c0eff`, `dd1543b`) |
| 2 | Nguyễn Văn Cường | 2A202603750 | Data & Probe Lead, Stress Test & QA Lead | Chuẩn bị ảnh/gold, geometry, probe/converter; chạy stress và tổng hợp báo cáo (`b825c54`, `bbfa72b`) |
| 3 | Nguyễn Anh Quân | 2A202603950 | Core Pipeline Lead | Hoàn thiện consistency/overlay, chạy main, phân tích ca chữ viết tay (`ca61465`, `54ae1e8`) |

Nhóm 3 người: xoá dòng 4 ở đây, trong `submission/group_info.json` và trong mục 0 của `submission/report.md`. Chia phần Stress Test & QA cho 3 người và ghi rõ trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

Mỗi thành viên tự hoàn thiện hai dòng trải nghiệm cá nhân bên dưới trước khi nộp.

## LaThaiMinh-2A202603756

- Vai trò: Infra & Sweep Lead.
- Phần đã làm (file / commit): `src/lab25/sweep.py`, `src/lab25/prompts.py`, token sweep; `78c0eff`, `dd1543b`.
- Điều đã hiểu được: Cách host `Qwen/Qwen3-VL-4B-Instruct` (4-bit) trên Colab T4 qua FastAPI + ngrok; mối quan hệ giữa `max_pixels` với `visual_tokens`, `latency_ms`, `peak_memory_mb` và cách chọn `sweet spot` (`100352`) trong `token_sweep.csv`; nguyên tắc chạy tuần tự để giữ nguyên vẹn hash chain `submission/raw_traces.jsonl`.
- Khó khăn và cách xử lý: Dán nhầm cả câu lệnh `ngrok config add-authtoken` vào Colab Secret và gặp lỗi `PyngrokNgrokError` (`Authtoken already set`) khi chạy lại cell cuối -> sửa lại chỉ lưu đúng chuỗi token trong `NGROK_AUTH_TOKEN` và bỏ qua `ngrok.set_auth_token` khi tunnel/runtime vẫn còn sống.

## NguyenVanCuong-2A202603750

- Vai trò: Data & Probe Lead, Stress Test & QA Lead.
- Phần đã làm (file / commit): `submission/images/`, `gold.jsonl`, `src/lab25/geometry.py`, `src/lab25/probe.py`, `submission/converter.py`, stress/report; `b825c54`, `bbfa72b`.
- Điều đã hiểu được: Ảnh mờ hoặc thiếu bằng chứng có thể khiến model quyết định sai thay vì từ chối. Chữ ra lệnh trong ảnh có thể làm lệch quyết định; gold box và nhãn đúng giúp đo được cả kết luận lẫn vùng bằng chứng.
- Khó khăn và cách xử lý: Kết quả và phần viết của các thành viên nằm ở nhiều file, khó tổng hợp nhất quán. Tôi đối chiếu gold.jsonl, prediction, raw trace và bảng metric trước khi ghép vào báo cáo chung.

## NguyenAnhQuan-2A202603950

- Vai trò: Core Pipeline Lead.
- Phần đã làm (file / commit): `src/lab25/geometry.py` (`box_errors`), `src/lab25/pipeline.py` (`enforce_consistency`), `src/lab25/overlay.py`, `submission/predictions_main.jsonl`, `submission/overlays/` và mục 7 `submission/report.md`; `ca61465`, `54ae1e8`.
- Điều đã hiểu được: Nguyên tắc Evidence-First và cách dùng `enforce_consistency` để ép đầu ra VLM về schema nhất quán (tự động chuyển sang `ABSTAIN` khi thiếu box hoặc box vi phạm ràng buộc diện tích/toạ độ); sự khác biệt giữa Decision Accuracy và Region IoU@0.5 / Strict Joint Pass (điển hình là ca `pod_01` đúng quyết định `APPROVE` nhưng khoanh cả tờ phiếu thay vì ô chữ ký nên IoU chỉ đạt 0.1238); và cách `raw_traces.jsonl` hash chain kết hợp `converter.py` giúp kiểm chứng box tái dựng từ `raw_response`.
- Khó khăn và cách xử lý: Phải phối hợp thứ tự chạy model tuần tự với các thành viên khác để không làm gãy hash chain của `submission/raw_traces.jsonl`, đồng thời phải hoàn thiện `box_errors` sớm cho Data Lead trước khi gán nhãn `gold.jsonl` và xử lý chuẩn xác EXIF/toạ độ biên khi vẽ overlay -> giải quyết bằng cách tách rõ thứ tự `git pull` → chạy → `commit/push`, kiểm tra trực quan ảnh trong `submission/overlays/` và viết script đối chiếu lại chuỗi băm cùng box tái dựng sau khi chạy `main`.
