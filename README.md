# Kiểm thử chống bịa đặt (Hallucination) và đánh giá chất lượng AI nội bộ

> **Nhóm chuyên môn:** AI Agent, Tự động hóa & BI Dữ liệu | **Kho độc lập:** `vbc-official/aia-ai-hallucination-qa-harness` | **Giấy phép:** MIT

Xây dựng bộ khung kiểm thử chất lượng AI tự động (LLM Evaluation Harness) để đo lường mức độ trung thực với tài liệu nguồn (Faithfulness), độ chính xác câu trả lời, khả năng từ chối đúng khi thiếu dữ liệu và phát hiện hồi quy trước mỗi lần cập nhật prompt hoặc mô hình.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Kiểm thử chống bịa đặt (Hallucination) và đánh giá chất lượng AI nội bộ** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Doanh nghiệp đã xây Chatbot RAG hoặc AI Agent nhưng hay gặp tình trạng sửa prompt cho câu này đúng thì câu khác lại trả lời sai (Regression).
- AI thỉnh thoảng tự bịa ra chính sách, giá bán hoặc tên hàm API không tồn tại với giọng điệu rất tự tin, gây mất niềm tin cho người dùng.
- Cần số liệu đánh giá khách quan (thay vì cảm tính 'thấy có vẻ ổn') để quyết định xem hệ thống AI đã đủ an toàn đưa ra cho khách hàng dùng chưa.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `aia-ai-hallucination-qa-harness` để thực hiện: Kiểm thử chống bịa đặt (Hallucination) và đánh giá chất lượng AI nội bộ."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Kiểm thử chống bịa đặt (Hallucination) và đánh giá chất lượng AI nội bộ."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Kiểm thử chống bịa đặt (Hallucination) và đánh giá chất lượng AI nội bộ."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Khung đánh giá RAG Triad & LLM-as-a-Judge: Context Relevance (Truy xuất đúng đoạn), Groundedness/Faithfulness (Trả lời bám sát context, không bịa) và Answer Relevance (Trả lời đúng trọng tâm câu hỏi).
- Nguyên tắc Golden Dataset & Regression Gate: mọi thay đổi về Prompt, Chunking, Embedding hay Model đều phải vượt qua bộ kiểm thử tự động trước khi deploy.
- Kiểm thử đối kháng (Adversarial / Red-teaming): kiểm tra các câu hỏi bẫy, câu hỏi ngoài phạm vi và nỗ lực Prompt Injection.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Hệ thống AI cần kiểm thử** | Endpoint API hoặc pipeline RAG/Agent hiện tại cùng thông số cấu hình. |
| **Bộ dữ liệu kiểm chuẩn (Golden Test Set)** | Tối thiểu 40-100 câu hỏi gồm: câu hỏi thường, câu hỏi nhiều điều kiện, câu hỏi ngoài phạm vi (phải từ chối) và câu hỏi bẫy. |
| **Đáp án chuẩn & Tài liệu nguồn kỳ vọng** | Câu trả lời tham chiếu và ID tài liệu/mục đúng cần được truy xuất. |
| **Ngưỡng chất lượng phát hành (Release Gate)** | Mức điểm tối thiểu bắt buộc đạt (ví dụ: Faithfulness >= 95%, Tỷ lệ từ chối đúng >= 90%). |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Hệ thống AI cần kiểm thử": "<Endpoint API hoặc pipeline RAG/Agent hiện tại cù>",
  "Bộ dữ liệu kiểm chuẩn (Golden Test Set)": "<Tối thiểu 40-100 câu hỏi gồm: câu hỏi thường, câ>",
  "Đáp án chuẩn & Tài liệu nguồn kỳ vọng": "<Câu trả lời tham chiếu và ID tài liệu/mục đúng c>",
  "Ngưỡng chất lượng phát hành (Release Gate)": "<Mức điểm tối thiểu bắt buộc đạt (ví dụ: Faithful>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Xây dựng Golden Test Set đa dạng theo 4 nhóm kịch bản
  - Thu thập câu hỏi thực tế từ log người dùng kết hợp bộ câu hỏi biên do chuyên gia nghiệp vụ biên soạn.
  - Phân bổ đủ 4 nhóm: (1) Tra cứu trực tiếp, (2) Tổng hợp nhiều đoạn, (3) Không có trong tài liệu (kỳ vọng từ chối), (4) Câu hỏi gài bẫy / Prompt Injection.

### Bước 2: Thiết lập các thước đo định lượng (Deterministic + LLM-as-a-Judge)
  - Đo bằng code thuần (Deterministic): Schema validity, có trích dẫn nguồn hợp lệ không, thời gian phản hồi (latency) và từ khóa bắt buộc/cấm.
  - Đo bằng LLM-as-a-Judge (chấm theo rubric 1-5 hoặc Pass/Fail với giải thích lý do) cho 3 tiêu chí: Context Recall, Faithfulness (chống bịa đặt) và Answer Correctness.

### Bước 3: Chạy kiểm thử tự động và phát hiện câu bịa đặt
  - Chạy toàn bộ Golden Test Set qua hệ thống, lưu lại đầy đủ: Câu hỏi - Context truy xuất được - Câu trả lời - Điểm từng tiêu chí.
  - Lọc toàn bộ các ca có `Faithfulness = Fail` (AI nói thông tin không nằm trong Context) để phân tích nguyên nhân gốc rễ.

### Bước 4: Hiệu chuẩn bộ chấm điểm (Judge Calibration) với con người
  - Cho chuyên gia con người chấm lại 20-30 mẫu ngẫu nhiên để kiểm tra xem LLM-as-a-Judge có chấm đồng thuận với người thật không (mục tiêu đồng thuận >= 85%).
  - Điều chỉnh rubric của Judge nếu phát hiện bộ chấm quá dễ dãi hoặc quá khắt khe.

### Bước 5: Tích hợp cổng kiểm duyệt phát hành (CI/CD Release Gate)
  - Tạo báo cáo so sánh giữa Phiên bản A (hiện tại) và Phiên bản B (mới sửa prompt/model) hiển thị rõ số ca cải thiện và số ca bị thụt lùi.
  - Chỉ cho phép đẩy lên production khi các chỉ số cốt lõi đạt ngưỡng Release Gate và không có lỗi nghiêm trọng mới phát sinh.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Hallucination Rate = (Số câu trả lời chứa thông tin không có căn cứ trong Context / Tổng số câu kiểm thử) * 100%; Mục tiêu < 2-5% tùy mức độ nhạy cảm.
- False Refusal Rate vs False Answer Rate: Cân bằng giữa việc không trả lời bừa (ưu tiên số 1) và không từ chối nhầm những câu thực sự có trong tài liệu.
- Quy tắc tách biệt Judge: Không dùng chính câu trả lời mẫu cũ để chấm cứng từng chữ (exact match) cho câu hỏi mở; chấm dựa trên các ý chính (Key Claims) và bằng chứng trong Context.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Chỉ thử nghiệm trên 5-10 câu hỏi 'vui vẻ' (happy path) rồi kết luận hệ thống không bịa đặt.
- [!] Không có nhóm câu hỏi ngoài phạm vi (Negative Test) khiến không phát hiện được việc AI luôn cố gắng bịa ra một câu trả lời cho vừa lòng người hỏi.
- [!] Dùng cùng một prompt/model yếu để tự chấm điểm chính mình mà không đối chiếu với người thật.

### Checklist đầu ra bắt buộc
- [ ] Bộ Golden Test Set >= 40 câu hỏi phân bổ đủ 4 nhóm kịch bản (kèm đáp án & nguồn chuẩn).
- [ ] Script chạy Eval tự động đo Context Recall, Faithfulness, Abstention Accuracy và Latency.
- [ ] Rubric chấm điểm LLM-as-a-Judge đã hiệu chuẩn với đánh giá của chuyên gia.
- [ ] Báo cáo so sánh A/B và tiêu chuẩn Release Gate trước khi deploy.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/aia-ai-hallucination-qa-harness.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\aia-ai-hallucination-qa-harness` (Windows) hoặc `~/.gemini/config/plugins/aia-ai-hallucination-qa-harness` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/aia-ai-hallucination-qa-harness/` vào `.agents/skills/aia-ai-hallucination-qa-harness` hoặc `.claude/skills/aia-ai-hallucination-qa-harness`.

### Cấu trúc tệp trong Repository
```text
aia-ai-hallucination-qa-harness/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/aia-ai-hallucination-qa-harness/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
