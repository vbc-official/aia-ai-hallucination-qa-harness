import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
