<#
.SYNOPSIS
PowerShell runner for standalone skill repository aia-ai-hallucination-qa-harness.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/aia-ai-hallucination-qa-harness'
)

$ErrorActionPreference = 'Stop'
$SkillId = '473'
$SkillSlug = 'aia-ai-hallucination-qa-harness'
$RepoUrl = 'https://github.com/vbc-official/aia-ai-hallucination-qa-harness.git'

$RequiredInputs = @(
    @{ Field = 'Hệ thống AI cần kiểm thử'; Detail = 'Endpoint API hoặc pipeline RAG/Agent hiện tại cùng thông số cấu hình.' },
    @{ Field = 'Bộ dữ liệu kiểm chuẩn (Golden Test Set)'; Detail = 'Tối thiểu 40-100 câu hỏi gồm: câu hỏi thường, câu hỏi nhiều điều kiện, câu hỏi ngoài phạm vi (phải từ chối) và câu hỏi bẫy.' },
    @{ Field = 'Đáp án chuẩn & Tài liệu nguồn kỳ vọng'; Detail = 'Câu trả lời tham chiếu và ID tài liệu/mục đúng cần được truy xuất.' },
    @{ Field = 'Ngưỡng chất lượng phát hành (Release Gate)'; Detail = 'Mức điểm tối thiểu bắt buộc đạt (ví dụ: Faithfulness >= 95%, Tỷ lệ từ chối đúng >= 90%).' }
)
$Checklist = @(
    'Bộ Golden Test Set >= 40 câu hỏi phân bổ đủ 4 nhóm kịch bản (kèm đáp án & nguồn chuẩn).',
    'Script chạy Eval tự động đo Context Recall, Faithfulness, Abstention Accuracy và Latency.',
    'Rubric chấm điểm LLM-as-a-Judge đã hiệu chuẩn với đánh giá của chuyên gia.',
    'Báo cáo so sánh A/B và tiêu chuẩn Release Gate trước khi deploy.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Kiểm thử chống bịa đặt (Hallucination) và đánh giá chất lượng AI nội bộ'
            Category = 'AI Agent, Tự động hóa & BI Dữ liệu'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
