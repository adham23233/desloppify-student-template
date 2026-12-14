#!/usr/bin/env python3
"""Evaluate Desloppify CI scan results and generate student feedback in Markdown.

This script uses only the Python standard library so it runs cleanly in GitHub Actions
without extra dependencies.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any


DIMENSION_LABELS_AR = {
    "File health": "صحة الملفات والبنية (File health)",
    "Code quality": "جودة الكود (Code quality)",
    "Security": "الأمان البرمجي (Security)",
    "Test health": "تغطية الاختبارات (Test health)",
}

DETECTOR_LABELS_AR = {
    "security": "أمان (Security)",
    "smells": "روائح الكود (Code Smells)",
    "unused": "كود غير مستخدم (Unused)",
    "dupes": "تكرار الكود (Duplication)",
    "structural": "تعقيد بنيوي (Structural)",
    "orphaned": "ملفات معزولة (Orphaned)",
    "test_coverage": "تغطية الاختبارات (Test Coverage)",
    "global_mutable_config": "حالة عامة متغيرة (Global Mutable State)",
    "cycles": "اعتمادية دائرية (Import Cycles)",
    "private_imports": "استيراد خاص (Private Imports)",
}


def load_json(path: Path, default: dict[str, Any]) -> dict[str, Any]:
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8-sig") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else default
    except (OSError, json.JSONDecodeError):
        return default


def progress_bar(score: float, width: int = 10) -> str:
    clamped = max(0.0, min(100.0, score))
    filled = round((clamped / 100.0) * width)
    return "█" * filled + "░" * (width - filled)


def extract_detector(issue_id: str) -> str:
    return issue_id.split("::", 1)[0] if "::" in issue_id else "other"


def extract_lines(detail: dict[str, Any]) -> str:
    if not isinstance(detail, dict):
        return "—"
    if "line" in detail and detail["line"] is not None:
        return f"L{detail['line']}"
    lines = detail.get("lines")
    if isinstance(lines, list) and lines:
        preview = ", ".join(f"L{n}" for n in lines[:4])
        if len(lines) > 4:
            preview += f" (+{len(lines) - 4})"
        return preview
    return "—"


def flatten_findings(findings_data: dict[str, Any]) -> list[dict[str, Any]]:
    by_file = findings_data.get("by_file", {})
    if not isinstance(by_file, dict):
        return []
    items: list[dict[str, Any]] = []
    for file_path, file_issues in by_file.items():
        if not isinstance(file_issues, list):
            continue
        for issue in file_issues:
            if not isinstance(issue, dict):
                continue
            issue_id = str(issue.get("id", ""))
            detail = issue.get("detail") or {}
            items.append(
                {
                    "file": file_path,
                    "id": issue_id,
                    "detector": extract_detector(issue_id),
                    "tier": int(issue.get("tier", 3)),
                    "confidence": str(issue.get("confidence", "medium")),
                    "summary": str(issue.get("summary", "")).strip(),
                    "lines": extract_lines(detail),
                    "severity": str(detail.get("severity", "")).lower()
                    if isinstance(detail, dict)
                    else "",
                    "remediation": str(detail.get("remediation", "")).strip()
                    if isinstance(detail, dict)
                    else "",
                }
            )
    return items


def build_markdown_report(
    status: dict[str, Any],
    findings_data: dict[str, Any],
    min_score: float,
    max_security: int,
    target_path: str,
) -> tuple[str, dict[str, Any]]:
    objective_score = float(status.get("objective_score", 0.0) or 0.0)
    stats = status.get("stats", {}) if isinstance(status.get("stats"), dict) else {}
    open_issues = int(stats.get("open", findings_data.get("total", 0)) or 0)

    all_findings = flatten_findings(findings_data)
    security_findings = [f for f in all_findings if f["detector"] == "security"]

    # Fallback to status.json Security failing count if findings.json is empty
    dim_scores = status.get("dimension_scores", {})
    status_sec_failing = 0
    if isinstance(dim_scores, dict) and isinstance(dim_scores.get("Security"), dict):
        status_sec_failing = int(dim_scores["Security"].get("failing", 0) or 0)

    security_count = max(len(security_findings), status_sec_failing)

    score_passed = objective_score >= min_score
    security_passed = security_count <= max_security
    gate_passed = score_passed and security_passed

    lines: list[str] = []
    lines.append("## 🎓 تقرير بوابة التقييم الآلي — Desloppify CI Grading Gate")
    lines.append("")

    if gate_passed:
        lines.append(
            "> ✅ **الحالة: مؤهَّل للتقييم النهائي (PASSED)** — مشروعك اجتاز جميع معايير الجودة والأمان الآلية بنجاح!"
        )
    else:
        lines.append(
            "> ❌ **الحالة: يحتاج مراجعة قبل التقييم النهائي (NEEDS REVISION)** — يرجى معالجة الملاحظات التالية ثم إعادة رفع الكود (`git push`)."
        )

    lines.append("")
    lines.append(f"- **المسار المفحوص:** `{target_path}`")
    lines.append("")

    # Summary Table
    lines.append("### 📊 ملخص نتيجة البوابة (Gate Summary)")
    lines.append("")
    lines.append("| المعيار | نتيجتك الحالية | الحد المطلوب | الحالة |")
    lines.append("| :--- | :---: | :---: | :---: |")
    lines.append(
        f"| **درجة الصحة الآلية (Objective Score)** | **{objective_score:.1f} / 100** | `>= {min_score:.1f}` | {'✅ ناجح' if score_passed else '❌ دون الحد المطلوب'} |"
    )
    lines.append(
        f"| **الملاحظات الأمنية (Security Issues)** | **{security_count}** | `<= {max_security}` | {'✅ آمن' if security_passed else '❌ يتطلب إصلاحاً فورياً'} |"
    )
    lines.append(
        f"| **إجمالي الملاحظات المفتوحة (Open Issues)** | **{open_issues}** | استرشادي | ℹ️ للتحسين المستمر |"
    )
    lines.append("")

    # Dimension Breakdown
    scorecard_dims = status.get("scorecard_dimensions", [])
    if isinstance(scorecard_dims, list) and scorecard_dims:
        lines.append("### 🧭 تفصيل أبعاد الجودة (Scorecard Dimensions)")
        lines.append("")
        lines.append("| البُعد | الدرجة | التقدم | الملاحظات المفتوحة |")
        lines.append("| :--- | :---: | :---: | :---: |")
        for dim in scorecard_dims:
            if not isinstance(dim, dict):
                continue
            raw_name = str(dim.get("name", "Unknown"))
            label = DIMENSION_LABELS_AR.get(raw_name, raw_name)
            dim_score = float(dim.get("score", 0.0) or 0.0)
            failing = int(dim.get("failing", 0) or 0)
            lines.append(
                f"| {label} | **{dim_score:.1f}%** | `{progress_bar(dim_score)}` | {failing} |"
            )
        lines.append("")

    # Security Findings Section
    if security_findings:
        lines.append("### 🚨 أولوية قصوى: ملاحظات الأمان (Security Alerts)")
        lines.append("")
        lines.append(
            "يجب معالجة الملاحظات الأمنية قبل أي تحسينات أخرى لحماية بيانات المستخدمين والطلاب:"
        )
        lines.append("")
        lines.append("| الملف | السطر | الخطورة | الوصف والتوجيه |")
        lines.append("| :--- | :---: | :---: | :--- |")
        severity_rank = {"high": 0, "medium": 1, "low": 2, "": 3}
        sorted_sec = sorted(
            security_findings,
            key=lambda x: (severity_rank.get(x["severity"], 3), x["file"], x["lines"]),
        )
        for item in sorted_sec[:12]:
            sev = item["severity"].upper() if item["severity"] else "INFO"
            summary = item["summary"].replace("|", "\\|")
            remediation = item["remediation"].replace("|", "\\|")
            desc = f"{summary}"
            if remediation:
                desc += f"<br>💡 *التوجيه:* {remediation}"
            lines.append(f"| `{item['file']}` | `{item['lines']}` | `{sev}` | {desc} |")
        if len(sorted_sec) > 12:
            lines.append("")
            lines.append(
                f"*...وهناك {len(sorted_sec) - 12} ملاحظة أمنية إضافية داخل ملف `findings.json` المرفق في Artifacts.*"
            )
        lines.append("")

    # Non-security Actionable Findings
    other_findings = [f for f in all_findings if f["detector"] != "security"]
    if other_findings:
        lines.append("### 🛠️ أبرز ملاحظات جودة الكود القابلة للإصلاح (Top Actionable Issues)")
        lines.append("")
        lines.append("| الفئة | الملف | السطر | المستوى | الملاحظة |")
        lines.append("| :--- | :--- | :---: | :---: | :--- |")
        # Sort by tier ascending (T1/T2 quick fixes first), then file
        sorted_other = sorted(
            other_findings, key=lambda x: (x["tier"], x["detector"], x["file"])
        )
        for item in sorted_other[:15]:
            det_label = DETECTOR_LABELS_AR.get(item["detector"], item["detector"])
            summary = item["summary"].replace("|", "\\|")
            lines.append(
                f"| {det_label} | `{item['file']}` | `{item['lines']}` | `T{item['tier']}` | {summary} |"
            )
        if len(sorted_other) > 15:
            lines.append("")
            lines.append(
                f"*عرضنا أهم 15 ملاحظة من أصل {len(sorted_other)}. يمكنك تحميل `desloppify-grading-report` من تبويب Artifacts لرؤية القائمة الكاملة وبطاقة الأداء `scorecard.png`.*"
            )
        lines.append("")

    # Actionable Student Next Steps
    lines.append("### 🚀 كيف تُصلح الملاحظات وتتحقق محلياً قبل الرفع القادم؟")
    lines.append("")
    lines.append("نفّذ الأوامر التالية على جهازك لتطبيق دورة الإصلاح المنهجية:")
    lines.append("```bash")
    lines.append(f"desloppify scan --profile ci --path {target_path}")
    lines.append("desloppify next --count 5")
    lines.append("```")
    lines.append(
        "بعد إصلاح الملاحظات، أعد الفحص محلياً للتأكد من ارتفاع `Objective Score` واختفاء الملاحظات الأمنية، ثم ارفع تعديلاتك (`git push`) ليُعاد تقييمك تلقائياً."
    )
    lines.append("")
    lines.append(
        "<sub>ملاحظة أكاديمية: هذا التقييم يغطي الفحص الآلي الميكانيكي (Objective). التقييم النهائي يشمل أيضاً المراجعة النوعية للمعمارية والكفاءة التربوية للمشروع.</sub>"
    )

    metrics = {
        "gate_passed": gate_passed,
        "objective_score": round(objective_score, 1),
        "security_issues": security_count,
        "open_issues": open_issues,
    }
    return "\n".join(lines) + "\n", metrics


def write_github_outputs(metrics: dict[str, Any]) -> None:
    github_output = os.environ.get("GITHUB_OUTPUT")
    if not github_output:
        return
    with open(github_output, "a", encoding="utf-8") as f:
        f.write(f"gate_passed={'true' if metrics['gate_passed'] else 'false'}\n")
        f.write(f"objective_score={metrics['objective_score']}\n")
        f.write(f"security_issues={metrics['security_issues']}\n")
        f.write(f"open_issues={metrics['open_issues']}\n")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate Desloppify CI scan output for student grading."
    )
    parser.add_argument("--status", required=True, help="Path to status.json")
    parser.add_argument("--findings", required=True, help="Path to findings.json")
    parser.add_argument("--output-md", required=True, help="Path to output Markdown file")
    parser.add_argument(
        "--min-score",
        type=float,
        default=80.0,
        help="Minimum Objective Score required to pass (default: 80.0)",
    )
    parser.add_argument(
        "--max-security",
        type=int,
        default=0,
        help="Maximum allowed open security issues (default: 0)",
    )
    parser.add_argument(
        "--target-path",
        default=".",
        help="Scanned target path (for display in feedback)",
    )
    args = parser.parse_args()

    status_data = load_json(Path(args.status), {})
    findings_data = load_json(Path(args.findings), {"total": 0, "by_file": {}})

    report_md, metrics = build_markdown_report(
        status=status_data,
        findings_data=findings_data,
        min_score=args.min_score,
        max_security=args.max_security,
        target_path=args.target_path,
    )

    output_path = Path(args.output_md)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report_md, encoding="utf-8")

    write_github_outputs(metrics)

    state_str = "PASSED" if metrics["gate_passed"] else "NEEDS REVISION"
    print(
        f"[Desloppify Gate] {state_str} | "
        f"Objective: {metrics['objective_score']}/100 (min {args.min_score}) | "
        f"Security issues: {metrics['security_issues']} (max {args.max_security}) | "
        f"Open issues: {metrics['open_issues']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
