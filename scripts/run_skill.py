#!/usr/bin/env python3
"""Python runner and input validator for aia-ai-hallucination-qa-harness."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "473",
  "slug": "aia-ai-hallucination-qa-harness",
  "title": "Kiểm thử chống bịa đặt (Hallucination) và đánh giá chất lượng AI nội bộ",
  "description": "Xây dựng bộ khung kiểm thử chất lượng AI tự động (LLM Evaluation Harness) để đo lường mức độ trung thực với tài liệu nguồn (Faithfulness), độ chính xác câu trả lời, khả năng từ chối đúng khi thiếu dữ liệu và phát hiện hồi quy trước mỗi lần cập nhật prompt hoặc mô hình.",
  "category": "AI Agent, Tự động hóa & BI Dữ liệu",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Hệ thống AI cần kiểm thử",
      "detail": "Endpoint API hoặc pipeline RAG/Agent hiện tại cùng thông số cấu hình."
    },
    {
      "field": "Bộ dữ liệu kiểm chuẩn (Golden Test Set)",
      "detail": "Tối thiểu 40-100 câu hỏi gồm: câu hỏi thường, câu hỏi nhiều điều kiện, câu hỏi ngoài phạm vi (phải từ chối) và câu hỏi bẫy."
    },
    {
      "field": "Đáp án chuẩn & Tài liệu nguồn kỳ vọng",
      "detail": "Câu trả lời tham chiếu và ID tài liệu/mục đúng cần được truy xuất."
    },
    {
      "field": "Ngưỡng chất lượng phát hành (Release Gate)",
      "detail": "Mức điểm tối thiểu bắt buộc đạt (ví dụ: Faithfulness >= 95%, Tỷ lệ từ chối đúng >= 90%)."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Xây dựng Golden Test Set đa dạng theo 4 nhóm kịch bản",
      "actions": [
        "Thu thập câu hỏi thực tế từ log người dùng kết hợp bộ câu hỏi biên do chuyên gia nghiệp vụ biên soạn.",
        "Phân bổ đủ 4 nhóm: (1) Tra cứu trực tiếp, (2) Tổng hợp nhiều đoạn, (3) Không có trong tài liệu (kỳ vọng từ chối), (4) Câu hỏi gài bẫy / Prompt Injection."
      ]
    },
    {
      "stepTitle": "Thiết lập các thước đo định lượng (Deterministic + LLM-as-a-Judge)",
      "actions": [
        "Đo bằng code thuần (Deterministic): Schema validity, có trích dẫn nguồn hợp lệ không, thời gian phản hồi (latency) và từ khóa bắt buộc/cấm.",
        "Đo bằng LLM-as-a-Judge (chấm theo rubric 1-5 hoặc Pass/Fail với giải thích lý do) cho 3 tiêu chí: Context Recall, Faithfulness (chống bịa đặt) và Answer Correctness."
      ]
    },
    {
      "stepTitle": "Chạy kiểm thử tự động và phát hiện câu bịa đặt",
      "actions": [
        "Chạy toàn bộ Golden Test Set qua hệ thống, lưu lại đầy đủ: Câu hỏi - Context truy xuất được - Câu trả lời - Điểm từng tiêu chí.",
        "Lọc toàn bộ các ca có `Faithfulness = Fail` (AI nói thông tin không nằm trong Context) để phân tích nguyên nhân gốc rễ."
      ]
    },
    {
      "stepTitle": "Hiệu chuẩn bộ chấm điểm (Judge Calibration) với con người",
      "actions": [
        "Cho chuyên gia con người chấm lại 20-30 mẫu ngẫu nhiên để kiểm tra xem LLM-as-a-Judge có chấm đồng thuận với người thật không (mục tiêu đồng thuận >= 85%).",
        "Điều chỉnh rubric của Judge nếu phát hiện bộ chấm quá dễ dãi hoặc quá khắt khe."
      ]
    },
    {
      "stepTitle": "Tích hợp cổng kiểm duyệt phát hành (CI/CD Release Gate)",
      "actions": [
        "Tạo báo cáo so sánh giữa Phiên bản A (hiện tại) và Phiên bản B (mới sửa prompt/model) hiển thị rõ số ca cải thiện và số ca bị thụt lùi.",
        "Chỉ cho phép đẩy lên production khi các chỉ số cốt lõi đạt ngưỡng Release Gate và không có lỗi nghiêm trọng mới phát sinh."
      ]
    }
  ],
  "rules": [
    "Hallucination Rate = (Số câu trả lời chứa thông tin không có căn cứ trong Context / Tổng số câu kiểm thử) * 100%; Mục tiêu < 2-5% tùy mức độ nhạy cảm.",
    "False Refusal Rate vs False Answer Rate: Cân bằng giữa việc không trả lời bừa (ưu tiên số 1) và không từ chối nhầm những câu thực sự có trong tài liệu.",
    "Quy tắc tách biệt Judge: Không dùng chính câu trả lời mẫu cũ để chấm cứng từng chữ (exact match) cho câu hỏi mở; chấm dựa trên các ý chính (Key Claims) và bằng chứng trong Context."
  ],
  "pitfalls": [
    "Chỉ thử nghiệm trên 5-10 câu hỏi 'vui vẻ' (happy path) rồi kết luận hệ thống không bịa đặt.",
    "Không có nhóm câu hỏi ngoài phạm vi (Negative Test) khiến không phát hiện được việc AI luôn cố gắng bịa ra một câu trả lời cho vừa lòng người hỏi.",
    "Dùng cùng một prompt/model yếu để tự chấm điểm chính mình mà không đối chiếu với người thật."
  ],
  "checklist": [
    "Bộ Golden Test Set >= 40 câu hỏi phân bổ đủ 4 nhóm kịch bản (kèm đáp án & nguồn chuẩn).",
    "Script chạy Eval tự động đo Context Recall, Faithfulness, Abstention Accuracy và Latency.",
    "Rubric chấm điểm LLM-as-a-Judge đã hiệu chuẩn với đánh giá của chuyên gia.",
    "Báo cáo so sánh A/B và tiêu chuẩn Release Gate trước khi deploy."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
