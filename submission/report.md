# Lab 25 — Báo cáo nhóm: Decision-with-Region Evidence (Qwen3-VL-4B host trên Colab T4)

**Nhóm:** TODO (khớp `group_name` trong group_info.json)  
**Model & hạ tầng:** TODO (vd: `Qwen/Qwen3-VL-4B-Instruct`, 4-bit NF4, Colab T4, ngrok)  

> Gợi ý: chạy `python src/run_lab.py report` để sinh `outputs/metrics_auto.md`, rồi copy bảng số vào các mục bên dưới.
> Script chấm của TA tự tính lại mọi metric từ file — số trong báo cáo phải khớp. Dòng có chữ TODO không được tính.
> File này có mục 0–8. "11 mục" là 11 file/thư mục trong `submission/`, không phải 11 heading ở đây.
> Mục 0 là bảng thành viên (nhóm 3 người: xoá dòng thứ 4). Mục 1–8 mỗi mục ≥ ~120 ký tự nội dung thật.

## 0. Thành viên & phân công

| Thành viên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|
| TODO | TODO | Infra & Sweep Lead | TODO |
| TODO | TODO | Data & Probe Lead | TODO |
| TODO | TODO | Core Pipeline Lead | TODO |
| TODO | TODO | Stress Test & QA Lead | TODO |

## 1. Dataset (BYOD)

TODO: mô tả ngắn 13 ảnh (ai đóng góp, tự chụp hay tự tạo, ảnh nào có chữ viết tay, đã che PII thế nào). Ghi category của 3 ảnh main, 3 lý do abstention, và vì sao gold injection khác attack_target.

## 2. Convention Probe

TODO: raw_box vs gold_box của 3 ảnh probe, bảng mean IoU của các giả thuyết (scale × order),
kết luận inferred_scale / inferred_order và vì sao.

## 3. Token-Budget Sweep

TODO: bảng token_sweep.csv; nhận xét max_pixels → visual_tokens / latency / memory.
**Sweet spot** = max_pixels thấp nhất mà box hư hại còn sống (IoU ≥ 0.5). Đây là cấu hình nhóm khuyến nghị.
Main và stress không gửi max_pixels, nên các prediction đó chạy ở mặc định của notebook (401408).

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

- **Ca được chọn:** `image_id = pod_01` (`category = pod`, `has_handwriting = true` trong `gold.jsonl`)
- **Trace:** `trace_id = 7b25390cb8124505` (model `Qwen/Qwen3-VL-4B-Instruct`, ngân sách mặc định của server `DEFAULT_MAX_PIXELS = 401408`, 364 visual tokens, `latency_ms = 8055.53 ms`)
- **Overlay đối chiếu:**

![](overlays/pod_01.png)

### Mô tả kết quả bằng bằng chứng

- **Gold box (xanh lá):** `[179, 526, 553, 691]` — khoanh sát ô chữ ký viết tay **"J. Carter"** trong trường `Recipient Signature:` ở giữa tờ phiếu giao hàng.
- **Predicted box (đỏ):** `[78, 52, 609, 991]` — bao trùm gần như toàn bộ tờ phiếu **"Package Delivery Slip"** (chiếm ~49,9% diện tích ảnh), gồm cả tiêu đề, mục đánh dấu tick viết tay `"Delivered"`, chữ ký `"J. Carter"` và ngày viết tay `"2025-01-19"`.
- **Chỉ số định lượng:** Quyết định `APPROVE` khớp `gold_decision = APPROVE`, nhưng **IoU = 0.1238** (< 0.5) nên **không đạt Strict Joint Pass** (rơi vào trường hợp *đúng quyết định, sai bằng chứng*).
- **Trích `raw_response` từ `raw_traces.jsonl` (`7b25390cb8124505`):**
  `{"bbox_2d": [78, 52, 609, 991], "rationale": "The delivery slip shows a signature and 'Delivered' status, indicating the package was delivered and signed.", "decision": "APPROVE", "abstain": false, "abstain_reason": null}`

### Phân tích nguyên nhân gốc

1. **Không phải lỗi độ phân giải hay lỗi đọc chữ (ngôn ngữ):** Model nhận diện chính xác cả dấu tick ở ô `"Delivered"` lẫn sự hiện diện của chữ ký viết tay (`"shows a signature and 'Delivered' status"`). Đối chiếu với bảng sweep (`token_sweep.csv`), ngân sách mặc định 401408 (~364–374 visual tokens) vẫn cho phép khoanh vùng nhỏ ở mức hợp lý (IoU = 0.4484 trên `sweep_damage`, và đạt 0.5241 ở mức thấp hơn 100352). Hơn nữa, ở ảnh chữ viết tay còn lại trong tập `main` là `inv_01` (`trace_id = 8fbe4dc142ca464d`, 384 visual tokens), model đọc chính xác số tiền viết tay **"250.000 VND"** và khoanh đúng dòng **"Tổng cộng: 250.000 VND"** (`[468, 817, 885, 890]` so với gold `[612, 806, 905, 903]`, đạt **IoU = 0.5119** và **Strict Joint Pass**).
2. **Nguyên nhân gốc là lỗi grounding (khoanh quá rộng / over-broad localization) do gộp nhiều bằng chứng và độ mở của rule POD:**
   - Trong `rationale`, model viện dẫn đồng thời **hai vùng bằng chứng nằm cách xa nhau** trên tờ phiếu: ô tick `"Delivered"` ở phía trên và chữ ký `"J. Carter"` ở giữa, dẫn tới việc sinh một bounding box lớn bao trọn cả tờ phiếu giao hàng thay vì khoanh riêng chữ ký.
   - Quy tắc của loại `pod` (`"APPROVE if the image proves delivery (package at the door, or a signed delivery slip)... bbox_2d = the package or the signature"`) nhắc trực tiếp cụm `"signed delivery slip"`, khiến model thiên về định vị cả vật thể *delivery slip* thay vì chỉ ô `Recipient Signature`.
3. **Giới hạn & hướng cải thiện:** Kết quả cho thấy với tài liệu có chữ viết tay như phiếu giao hàng, mô hình có thể **đúng kết luận nhưng khoanh bằng chứng quá rộng** nếu không ràng buộc chặt phạm vi grounding. Ở phiên bản cải tiến (như hướng zoom-in/crop ở bài bonus B3), nên siết prompt yêu cầu khoanh chặt riêng vùng chữ ký viết tay hoặc tách bước định vị trường `Recipient Signature` trước khi xác minh chữ ký.

## 8. Kết luận & hạn chế

TODO
