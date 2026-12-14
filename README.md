# 🎓 بوابة التقييم الآلي لمشاريع الطلاب على GitHub (Desloppify CI Grading Gate)

[![ابدأ مشروعك من هذا القالب](https://img.shields.io/badge/Use%20this%20template-%D8%A7%D8%A8%D8%AF%D8%A3%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%D9%83%20%D8%A7%D9%84%D8%A2%D9%86-2ea44f?style=for-the-badge&logo=github)](https://github.com/adham23233/desloppify-student-template/generate)

مستودع قالب جاهز للتشغيل الفوري يُفعّل **فحصاً آلياً فورياً لجودة وأمان كود مشاريع الطلاب** على GitHub عند كل عملية رفع (`push`) أو طلب سحب (`Pull Request`) باستخدام:

```bash
desloppify scan --profile ci
```

---

## 👨‍🎓 للطالب: كيف تبدأ مشروعك وتسليمه في 4 خطوات؟

1. **أنشئ مستودع مشروعك بضغطة واحدة** من هذا القالب عبر الرابط المباشر:  
   👉 https://github.com/adham23233/desloppify-student-template/generate
2. **أضف كود مشروعك** داخل المستودع الجديد، ولا تحذف مجلد `.github/`.
3. **افحص مشروعك محلياً قبل الرفع (اختياري ومُوصى به):**
   ```bash
   pip install "desloppify[full]" bandit
   desloppify scan --profile ci --path .
   desloppify next --count 5
   ```
4. **ارفع تعديلاتك (`git push` أو افتح `Pull Request`) واقرأ التغذية الراجعة الفورية:**
   - افتح تبويب **Actions** ← اختر آخر تشغيل ← اقرأ التقرير الكامل في **Summary** (أو تعليق البوت التلقائي على الـ Pull Request).
   - ابدأ دائماً بإصلاح **ملاحظات الأمان (Security Alerts)** أولاً، ثم عالج ملاحظات جودة الكود (`T1`/`T2` أولاً).
   - أعد الرفع حتى تحصل على الشارة:
     > ✅ **الحالة: مؤهَّل للتقييم النهائي (PASSED)**
   - عند التسليم النهائي، شارك رابط مستودعك (أو رابط آخر تشغيل ناجح في Actions) مع أستاذ المقرر.

---

## 📦 محتويات القالب

```text
desloppify-student-template/
├── .github/
│   ├── workflows/
│   │   └── desloppify-grading-gate.yml   # ملف GitHub Actions الرئيسي
│   └── scripts/
│       └── evaluate_submission.py        # سكربت تقييم النتائج وتوليد التغذية الراجعة
└── README.md                             # دليل الطالب والمدرس
```

---

## ⚙️ ماذا تفعل البوابة تلقائياً عند كل تسليم؟

1. **فحص سريع وموضوعي (`--profile ci`)**: تُشغّل `desloppify scan --profile ci` مع `bandit` لاكتشاف الثغرات الأمنية وروائح الكود والكود الميت ومشاكل البنية والتغطية الاختبارية.
2. **تغذية راجعة فورية بالعربية**:
   - تُنشئ تقريراً منظماً يظهر مباشرة في **GitHub Actions Job Summary** (حتى عند الرفع المباشر على `main`).
   - تُضيف أو تُحدّث **تعليقاً تلقائياً واحداً على الـ Pull Request** (دون تكرار مع كل commit جديد).
3. **بطاقة أداء مرئية (Scorecard Artifact)**: ترفع ملف `scorecard.png` مع `feedback.md` و`status.json` و`findings.json` لمدة 30 يوماً لمراجعة المدرس والطالب.
4. **قرار بوابة التقييم (Pass / Needs Revision)**: تتحقق من تحقيق الحد الأدنى لـ `Objective Score` وعدم تجاوز الحد المسموح به للثغرات الأمنية.

---

## 🧑‍🏫 لعضو هيئة التدريس: تخصيص معايير التقييم

### 1. مشاركة القالب مع الطلاب
شارك الرابط المباشر التالي في منصة المقرر (Moodle / Google Classroom / Blackboard / Classroom 50):
```text
https://github.com/adham23233/desloppify-student-template/generate
```

### 2. تعديل عتبات النجاح بدون تعديل الكود (اختياري)
من `Settings` → `Secrets and variables` → `Actions` → تبويب **Variables**:

| المتغير (Variable) | القيمة الافتراضية | الوصف |
| :--- | :---: | :--- |
| `DESLOPPIFY_TARGET_PATH` | `.` | المسار المفحوص داخل المستودع (مثلاً `src`). |
| `DESLOPPIFY_MIN_OBJECTIVE_SCORE` | `80` | الحد الأدنى لدرجة الفحص الآلي (`Objective Score`) من 100. |
| `DESLOPPIFY_MAX_SECURITY_ISSUES` | `0` | الحد الأقصى للملاحظات الأمنية المسموح بها (يُفضّل `0`). |
| `DESLOPPIFY_FAIL_ON_GATE` | `true` | `true` = بوابة إلزامية، `false` = تغذية راجعة تكوينية فقط. |

### 3. عتبات أكاديمية مقترحة حسب مستوى المقرر

| نوع التكليف / المقرر | `MIN_OBJECTIVE_SCORE` | `MAX_SECURITY_ISSUES` | `FAIL_ON_GATE` |
| :--- | :---: | :---: | :---: |
| **معمل تدريبي / الأسابيع الأولى (تقييم تكويني)** | `70` | `0` | `false` |
| **مشروع مقرر فصلي** | `80` | `0` | `true` |
| **مشروع تخرج / برمجية تعليمية للنشر** | `85` | `0` | `true` |

> **لماذا نعتمد على `Objective Score` في بوابة CI؟**  
> لأن معادلة Desloppify الكاملة هي `25% فحص آلي + 75% مراجعة نوعية (Subjective)`. في التشغيل الآلي على GitHub Actions يُعد **`Objective Score`** (المقاس من 100 للفحص الميكانيكي فقط) مع **مؤشر الأمان (`Security`)** المقياس الأدق والأعدل لبوابة الـ CI، بينما يظل التقييم النوعي والتربوي في يد عضو هيئة التدريس عند التحكيم النهائي.
