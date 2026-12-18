#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="473"
SKILL_SLUG="aia-ai-hallucination-qa-harness"
REPO_URL="https://github.com/vbc-official/aia-ai-hallucination-qa-harness.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Hệ thống AI cần kiểm thử" "Endpoint API hoặc pipeline RAG/Agent hiện tại cùng thông số cấu hình."
  printf '  - %s: %s\n' "Bộ dữ liệu kiểm chuẩn (Golden Test Set)" "Tối thiểu 40-100 câu hỏi gồm: câu hỏi thường, câu hỏi nhiều điều kiện, câu hỏi ngoài phạm vi (phải từ chối) và câu hỏi bẫy."
  printf '  - %s: %s\n' "Đáp án chuẩn & Tài liệu nguồn kỳ vọng" "Câu trả lời tham chiếu và ID tài liệu/mục đúng cần được truy xuất."
  printf '  - %s: %s\n' "Ngưỡng chất lượng phát hành (Release Gate)" "Mức điểm tối thiểu bắt buộc đạt (ví dụ: Faithfulness >= 95%, Tỷ lệ từ chối đúng >= 90%)."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Bộ Golden Test Set >= 40 câu hỏi phân bổ đủ 4 nhóm kịch bản (kèm đáp án & nguồn chuẩn)."
  printf '%s\n' "2. [ ] Script chạy Eval tự động đo Context Recall, Faithfulness, Abstention Accuracy và Latency."
  printf '%s\n' "3. [ ] Rubric chấm điểm LLM-as-a-Judge đã hiệu chuẩn với đánh giá của chuyên gia."
  printf '%s\n' "4. [ ] Báo cáo so sánh A/B và tiêu chuẩn Release Gate trước khi deploy."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
