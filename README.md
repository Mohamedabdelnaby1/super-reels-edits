# Super Reels Edits

![Illustrated timeline for a food reel with presenter, crunch and sauce cutaways, continuous dialogue, and timed sound effects.](docs/assets/editing-map.png)

**تنقية صوت، مونتاج ديناميكي، وB-roll مرتبط باللي بيتقال.** مهارة لتحرير الريلز والفيديوهات القصيرة في **Adobe Premiere Pro** و**After Effects** من خلال Codex أو Claude Code. تنفع للمراجعات، الشروحات، المقابلات، الأكل، والإعلانات.

[طريقة التشغيل](#quick-start) · [أمثلة المونتاج](#examples) · [دليل Adobe MCP](super-reels-edits/references/adobe-mcp.md)

## من الصوت الخام للتصدير

| الخطوة | التنفيذ |
| --- | --- |
| **تنقية الصوت** | اختار صوت المتكلم، قلّل الضوضاء، وراجع وضوح الجمل ومزامنة الـWAV مع الصورة قبل القص والكابتشن. |
| **الإيقاع** | اربط القطعات والزوم بالكلام أو حركة الكادر. سيب مساحة للحظة الكشف أو النتيجة عشان تتقري. **السرعة 1.00× افتراضيًا، والتسريع اختياري.** |
| **لقطات B-roll** | اختار لقطة توضّح الفعل أو تثبت التفصيلة، وحدد دخولها وخروجها واللقطة اللي هترجع لها. |
| **التشطيب** | كابتشن عربي تدريجي بترجمة إنجليزي صغيرة، مؤثرات على لحظات الحركة، وتلوين مناسب للخامة. |
| **التسليم** | مشروع Adobe قابل للتعديل، وفيديو نهائي متراجع، ومقارنة Before / After لو مطلوبة. |

<a id="examples"></a>

## أمثلة عملية

### ريل أكل · 12 ثانية

| الوقت | الصورة والصوت | الهدف |
| --- | --- | --- |
| `00:00–00:01.68` | المقدم يعرّف الطبق في لقطة واحدة | الكلام وصورة الطبق يكملوا بعض من البداية. |
| `00:02.12–00:03.48` | لقطة قريبة للكسر مع صوت القرمشة | المتفرج يشوف ويسمع القوام في نفس اللحظة. |
| `00:05.12–00:07.20` | لقطة صب الصوص لحد ما يبان على الأكل | الحركة ونتيجتها يبقوا واضحين قبل الرجوع. |
| `00:08.60–00:12.00` | رجوع للمقدم أثناء التذوق والحكم مع حركة هادية | النتيجة تتقال في لقطة واحدة. |

[خطة ريل الأكل بصيغة JSON](super-reels-edits/examples/food-cutaways.json)

### شرح برنامج · 18 ثانية

عند **00:03.68** تدخل لقطة الشاشة قبل الضغط على إعداد التصدير، وتفضل لحد ما اللوحة تفتح وتتبان. عند **00:09.92** تظهر مقارنة النتيجتين بوقت كفاية لقراءة الفرق. بعدها ترجع للمقدم عشان يلخّص الخطوة بصوته الطبيعي. [خطة الشرح بصيغة JSON](super-reels-edits/examples/tutorial-cutaways.json)

### تنقية صوت مقابلة

لو فيه صوت تكييف ثابت، جرّب **Static Denoiser** في Auphonic على صوت المتكلم عند السماح بالرفع. سيب القص التلقائي مقفول عشان المزامنة، واستورد WAV وقارن الصوت قبل وبعد بنفس مستوى السماع. راجع مخارج الحروف وآخر الجمل والمزامنة. [دليل تنقية الصوت](super-reels-edits/references/dialogue-cleanup.md)

لفحص مثال الـB-roll، شغّل الأمر ده من جذر المستودع.

```sh
python super-reels-edits/scripts/check_cutaway_plan.py super-reels-edits/examples/food-cutaways.json
```

الفحص يراجع أوقات اللقطات، مساحة الانتقال في المصدر، ومنع الـB-roll من قطع المقاطع اللي لازم تفضل متصلة.

<a id="quick-start"></a>

## التشغيل

نزّل المستودع أو اعمل Clone. انسخ مجلد `super-reels-edits` الداخلي بالكامل للمسار المناسب.

| الأداة | مكان المهارة | الاستدعاء |
| --- | --- | --- |
| **Codex** | `~/.codex/skills/super-reels-edits/` | `$super-reels-edits` |
| **Claude Code** | `~/.claude/skills/super-reels-edits/` | `/super-reels-edits` |

وصّل Premiere وAfter Effects من [دليل Adobe MCP](super-reels-edits/references/adobe-mcp.md)، وافتح جلسة جديدة. تشغيل Adobe محتاج الوصول للبرنامجين على الجهاز. للتخطيط تقدر تستخدم جلسة سحابية. راجع [دليل مهارات Claude Code](https://code.claude.com/docs/en/skills) و[توثيق MCP](https://code.claude.com/docs/en/mcp).

السكربتات بتحتاج Python وFFmpeg/FFprobe. ثبّت حزم Python من جذر المستودع.

```sh
python -m pip install -r super-reels-edits/requirements.txt
```

**طلب ممكن تبدأ بيه**

> استخدم Super Reels Edits على الملفات المرفقة. ابدأ بتنقية صوت المتكلم، وسيب السرعة الطبيعية. خلّي الإيقاع أسرع بالقطعات والحركة، وحط B-roll على الفعل اللي بشرحه. صدّر نسخة 9:16 بكابتشن عربي وإنجليزي.

<details>
<summary><strong>أدلة وأدوات إضافية</strong></summary>

- [المهارة](super-reels-edits/SKILL.md)
- [المونتاج الديناميكي والـB-roll](super-reels-edits/references/dynamic-editing.md)
- [الكابتشن العربي والإنجليزي](super-reels-edits/references/kinetic-captions.md)
- [الحركة والانتقالات والمؤثرات الصوتية](super-reels-edits/references/studio-motion-and-sound.md)
- [تصدير Adobe ومراجعة Before / After](super-reels-edits/references/adobe-production.md)

</details>
