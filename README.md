# 🎓 بوابة التقييم الآلي لمشاريع الطلاب على GitHub (Desloppify CI Grading Gate)

حزمة جاهزة للتشغيل الفوري تُمكّن أعضاء هيئة التدريس من تفعيل **فحص آلي فوري لجودة وأمان كود مشاريع الطلاب** على GitHub أو **GitHub Classroom** عند كل عملية رفع (`push`) أو طلب سحب (`Pull Request`) باستخدام:

```bash
desloppify scan --profile ci
```

---

## 📦 محتويات الحزمة

```text
ci-grading-gate/
├── .github/
│   ├── workflows/
│   │   └── desloppify-grading-gate.yml   # ملف GitHub Actions الرئيسي
│   └── scripts/
│       └── evaluate_submission.py        # سكربت تقييم النتائج وتوليد التغذية الراجعة
└── README.md                             # دليل الإعداد والاستخدام للمدرس والطالب
```

---

## ⚙️ ماذا تفعل البوابة تلقائياً عند كل تسليم؟

1. **فحص سريع وموضوعي (`--profile ci`)**: تُشغّل `desloppify scan --profile ci` مع `bandit` لاكتشاف الثغرات الأمنية وروائح الكود والكود الميت ومشاكل البنية والتغطية الاختبارية.
2. **تغذية راجعة فورية للطالب**:
   - تُنشئ تقريراً عربياً منظماً يظهر مباشرة في **GitHub Actions Job Summary** (حتى عند الرفع المباشر على `main`).
   - تُضيف أو تُحدّث **تعليقاً تلقائياً واحداً على الـ Pull Request** (دون تكرار مزعج مع كل commit جديد).
3. **بطاقة أداء مرئية (Scorecard Artifact)**: ترفع ملف `scorecard.png` مع `feedback.md` و `status.json` و `findings.json` لمدة 30 يوماً لمراجعة المدرس والطالب.
4. **قرار بوابة التقييم (Pass / Needs Revision)**: تتحقق من تحقيق الحد الأدنى لـ `Objective Score` وعدم تجاوز الحد المسموح به للثغرات الأمنية.

---

## 🧑‍🏫 خطوات التفعيل للمدرس (في دقيقتين)

### 1. إضافة الملفات إلى مستودع القالب (Template Repo / GitHub Classroom)
انسخ مجلد `.github/` كاملاً إلى جذر مستودع المشروع (أو مستودع القالب في GitHub Classroom):
- `.github/workflows/desloppify-grading-gate.yml`
- `.github/scripts/evaluate_submission.py`

> **ملاحظة مهمة:** تأكد من تفعيل صلاحية التعليق في المستودع إن لزم الأمر عبر:  
> `Settings` → `Actions` → `General` → `Workflow permissions` → اختر **Read and write permissions** (الـ workflow يطلب `pull-requests: write` تلقائياً).

### 2. تخصيص معايير التقييم بدون تعديل الكود (اختياري)
يمكنك تعديل عتبات النجاح لكل مقرر أو تكليف عبر:  
`Settings` → `Secrets and variables` → `Actions` → تبويب **Variables**:

| المتغير (Variable) | القيمة الافتراضية | الوصف |
| :--- | :---: | :--- |
| `DESLOPPIFY_TARGET_PATH` | `.` | المسار المفحوص داخل المستودع (مثلاً `src` أو `demo-edtech-app`). |
| `DESLOPPIFY_MIN_OBJECTIVE_SCORE` | `80` | الحد الأدنى لدرجة الفحص الآلي (`Objective Score`) من 100. |
| `DESLOPPIFY_MAX_SECURITY_ISSUES` | `0` | الحد الأقصى للملاحظات الأمنية المسموح بها (يفضل `0`). |
| `DESLOPPIFY_FAIL_ON_GATE` | `true` | `true` = بوابة إلزامية توقف النجاح، `false` = تغذية راجعة استرشادية فقط. |

### 3. عتبات أكاديمية مقترحة حسب مستوى المقرر

| نوع التكليف / المقرر | `MIN_OBJECTIVE_SCORE` | `MAX_SECURITY_ISSUES` | `FAIL_ON_GATE` |
| :--- | :---: | :---: | :---: |
| **معمل تدريبي / الأسابيع الأولى (تقييم تكويني)** | `70` | `0` | `false` |
| **مشروع مقرر فصلي** | `80` | `0` | `true` |
| **مشروع تخرج / برمجية تعليمية للنشر** | `85` | `0` | `true` |

> **لماذا نعتمد على `Objective Score` في بوابة CI؟**  
> لأن معادلة Desloppify الكاملة هي `25% فحص آلي + 75% مراجعة نوعية (Subjective)`. في التشغيل الآلي على GitHub Actions لا توجد مراجعة نوعية بشرية، ولذلك يُعد **`Objective Score`** (المقاس من 100 للفحص الميكانيكي فقط) مع **مؤشر الأمان (`Security`)** المقياس الأدق والأعدل لبوابة الـ CI، بينما يظل التقييم النوعي والتربوي في يد عضو هيئة التدريس عند التحكيم النهائي.

---

## 👨‍🎓 دليل الطالب: كيف تستفيد من البوابة قبل التسليم النهائي؟

1. **افحص مشروعك محلياً قبل الرفع:**
   ```bash
   pip install "desloppify[full]" bandit
   desloppify scan --profile ci --path .
   desloppify next --count 5
   ```
2. **ارفع تعديلاتك إلى GitHub (`git push` أو افتح `Pull Request`).**
3. **اقرأ التغذية الراجعة الفورية:**
   - افتح تعليق البوت على الـ Pull Request، أو افتح تبويب **Actions** ← اختر آخر تشغيل ← اقرأ قسم **Summary**.
   - ابدأ دائماً بإصلاح **ملاحظات الأمان (Security Alerts)** أولاً، ثم عالج الملاحظات حسب المستوى (`T1`/`T2` أولاً).
4. **أعد الرفع حتى تحصل على شارة:**
   > ✅ **الحالة: مؤهَّل للتقييم النهائي (PASSED)**

---

## 🧪 اختبار السكربت محلياً (للتأكد قبل النشر)

يمكنك تجربة البوابة محلياً على أي مجلد مشروع (مثلاً `workshop-ai-edtech-quality/demo-edtech-app`):

```powershell
python -m desloppify scan --profile ci --path "workshop-ai-edtech-quality/demo-edtech-app" --state .tmp_state.json --no-badge
python -m desloppify status --state .tmp_state.json --json > .tmp_status.json
python -m desloppify show "*" --status open --state .tmp_state.json --no-budget --output .tmp_findings.json
python ci-grading-gate/.github/scripts/evaluate_submission.py `
  --status .tmp_status.json `
  --findings .tmp_findings.json `
  --output-md .tmp_feedback.md `
  --min-score 80 `
  --max-security 0 `
  --target-path "workshop-ai-edtech-quality/demo-edtech-app"
```
