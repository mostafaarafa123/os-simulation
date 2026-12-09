# شرح الجزء بتاعي: GUI + CLI + AI (Member 7)

## 1. الفكرة العامة
الواجهة (GUI و CLI) عمرها ما بتكلم أي service على طول. كل حاجة بتعدي على:
```python
kernel.syscall("memory", "allocate", pid=1, size=200)
# بيرجع {"ok": True, "data": ...}  أو  {"ok": False, "error": "..."}
```
كده الواجهة مش مربوطة بكود حد معين، والـ kernel بيمسك أي غلطة فالبرنامج مابيقعش. وده نفس فكرة الـ system call في نظم التشغيل.

## 2. الملفات
```
ui/
  cli.py              الـ CLI (كل الأوامر)
  common.py           دوال صغيرة للـ CLI والـ GUI، وفي أوله أسماء الاختيارات (الخوارزميات والأجهزة...)
  mock_services.py    services وهمية عشان نجرب قبل ما التيم يخلص
  demo.py             تشغيل الواجهة على البيانات الوهمية
  REQUIREMENTS_FROM_TEAM.md   المطلوب من كل عضو
  gui/
    app.py            الشباك الرئيسي + شريط اللوج
    base_tab.py       الكلاس الأب لكل التابات (+ لوحة الـ AI)
    widgets.py        جدول، وخانات إدخال، ورسومات على Canvas
    *_tab.py          تاب لكل service + Dashboard
ai/
  cli_model.py        موديل الـ AI بتاع الـ CLI
  train_cli_model.ipynb نوتبوك التدريب والاختبار
  data/cli_dataset.csv  الداتا
tests/test_ui.py      التستات
```

## 3. الـ CLI (`ui/cli.py`)
- مبني على مكتبة `cmd` اللي جاية مع Python. أي method اسمها `do_kill` بتبقى أمر اسمه `kill`، والـ docstring بتاعها هو الـ help.
- `ask(service, call, **args)` بتعمل الـ syscall: لو نجح بترجع True، ولو فشل بتطبع `ERROR`.
- `words(line, n, usage)` بتقسّم السطر لكلمات، ولو ناقصة بتطبع طريقة الاستخدام.
- `onecmd` بتمسك أي `ValueError` (رقم غلط أو argument ناقص)، فالـ console مابيقعش.
- الأوامر: `ps new run compare kill`، و`mem memstats alloc free`، و`ls cat touch write append mkdir rm mv cp rename info`، و`send recv shm pipe msgs`، و`io devices iolog`، و`demo lock unlock locks`، و`status ai aicompare sys help exit`.
- **الـ AI:** لو كتبت حاجة مش أمر، `cmd` بتنادي `default()`، واحنا بنبعت السطر لـ `guess()` في `ai/cli_model.py`. لو الموديل فهمه بينفّذ الأمر، ولو الـ AI مقفول بيقترح أقرب أمر بـ `difflib`.

## 4. الـ GUI (`ui/gui/`)
- **tkinter** لأنها جاية مع Python، والرسومات (Gantt والميموري والـ bars) مرسومة بإيدينا على `Canvas`.
- **التابات:** Dashboard، وتاب لكل service بنفس ترتيب `ALL_SERVICES`.
- **كل تاب** بيورث من `BaseTab` وبيكتب حاجتين: `build()` بتعمل الـ widgets، و`refresh()` بتجيب الداتا. و`BaseTab` بيدّي كل تاب لوحة AI فيها checkbox بيبعت `set_ai`، وزرار بيبعت `ai_compare` ويرسم AI off/on.
- **كل زرار** بينادي `self.call(...)` اللي بتعمل `kernel.syscall` وتحط الغلطة (لو فيه) في شريط اللوج تحت.
- **`update_loop()`** بتشتغل كل 200ms بـ `root.after`: بتعرض رسايل اللوج الجديدة من `drain()`، وبتحدّث التاب المفتوح كل ثانيتين.

## 5. البيانات الوهمية (`ui/mock_services.py`)
6 كلاسات (`FakeScheduler` و`FakeMemory` و...) بنفس أسماء الـ calls ونفس شكل الإجابة، بس الأرقام متألفة (الـ scheduler دايماً FCFS والميموري دايماً first fit).

الـ scheduler فيه 3 خوارزميات بس: `FCFS` و`SJF` و`RR` (بالـ quantum)، وزيادة عليهم `SJF_AI` بتاعة الـ AI. الأسماء دي في `ALGORITHMS` في `ui/common.py`.
```
py -m ui.demo          GUI على بيانات وهمية
py -m ui.demo --cli    CLI على بيانات وهمية
py main.py             على كود التيم الحقيقي
```
**إيه الوهمي وهيتغير بالحقيقي؟** كل مكان عليه `TODO Member` (دوّر عليها في VS Code بـ Ctrl+Shift+F). الجدول بالملف ورقم السطر في `ui/REQUIREMENTS_FROM_TEAM.md`. التيم مش هيعدل `mock_services.py`، لأن `py main.py` بيشغل الكود الحقيقي. الملف ده للديمو والتستات بس.

## 6. موديل الـ AI (`ai/cli_model.py`)
- **المهمة:** الجملة تدخل والأمر يطلع، من بين 27 أمر.
- **الموديل:** `TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))` + `LogisticRegression`. قطع حروف بدل كلمات، عشان `prosesses` و`processes` بيشتركوا في قطع كتير، فالأخطاء الإملائية بتتفهم.
- **`to_command()`** بتطلّع الأرقام والأسماء من الجملة بـ regex: `"allocate 300 kb for process 2"` بتبقى `alloc 2 300`.
- **الداتا:** جمل عملناها (بعضها فيها أخطاء إملائية)، وجمل حقيقية من NL2Bash، و37 جملة اختبار كتبناها بإيدينا.
- **النتايج** على جمل الموديل ماشافهاش:

| | جملنا | جمل حقيقية |
|---|---|---|
| من غير AI | 13.5% | 0.9% |
| AI | **91.9%** | **94.5%** |

- **النوتبوك:** بـ pandas. بيقرا الـ CSV، ويدرّب، ويختبر، وفيه confusion matrix وجدول بالغلطات، وفي الآخر بيحفظ الموديل.

## 7. التستات
`py -m unittest discover tests`: أوامر الـ CLI على البيانات الوهمية، وكل الأوامر على كود التيم الحقيقي (مفيش crash)، والموديل، والـ GUI.

## 8. أسئلة متوقعة
- **اتأكدت إن الـ AI مفيد إزاي؟** باختبار على جمل الموديل ماشافهاش، ومقارنة بالـ CLI من غير AI.
- **ليه char n-grams؟** لأن الغلطة الإملائية بتغيّر حرف واحد، فأغلب القطع بتفضل زي ما هي.
- **عرضت الواجهة إزاي قبل ما التيم يخلص؟** بالـ fake services اللي بترد بنفس الشكل.
