# Simulation methodology | روش‌شناسی شبیه‌سازی

Impact of Discharge-Headway Variability on the Performance and Reliability of Queue-Responsive Traffic Signal Control: A Discrete-Event Simulation Study

[English](#english) · [فارسی](#فارسی)

## English

### 1. Study design

We studied how discharge-headway variability affects performance and reliability at an isolated signalized intersection. We kept the mean headway at 2 seconds and compared two queue-responsive variants, QR-1 and QR-2, separately with the same Webster fixed-time plan. The [three research questions](../README.md#research-questions) remain unchanged.

Each simulation started with empty queues and a green light on road A. We observed the entire 3,600-second run without a warm-up period. The design included 4 demand profiles, 4 coefficients of variation (CVs), 100 replications per combination and 3 controllers. This produced 1,600 matched groups, 4,800 simulations and 48 controller-specific summaries.

### 2. Intersection and event sequence

The Python discrete-event model represents vehicles as individual entities on two conflicting approaches, A and B. Each road has an unbounded point queue served in arrival order. The event list tracks arrivals, departures, signal changes and QR decisions. The state includes the queues, current phase, elapsed green and pending departures.

After each green, the signal displays yellow for 5 seconds and all-red for 1 second. No vehicle crosses during clearance. A vehicle arriving at an empty green queue may cross immediately if the required spacing has elapsed. A queue waiting through red starts discharging after a fresh headway, with no additional start-up penalty.

All three controllers count departures exactly at green end before changing phase. A later scheduled departure is cancelled. The vehicle keeps its place and receives a new headway at the next green. The controller never extends green solely to complete a pending departure.

### 3. Demand and discharge headways

We generated independent Poisson arrivals on the two roads. For an hourly rate $q$, the mean exponential interarrival time is $3600/q$ seconds. The table gives assumed demand rates and the resulting fixed timings. Displayed green times are rounded to two decimal places where needed.

| Demand | A (veh/h) | B (veh/h) | Cycle (s) | Green A (s) | Green B (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Moderate | 350 | 350 | 40 | 14 | 14 |
| High | 700 | 700 | 105 | 46.5 | 46.5 |
| Asymmetric | 650 | 250 | 50 | 27.44 | 10.56 |
| Time-varying (Peak) | 350 / 700 / 350 | 350 / 700 / 350 | 50 | 19 | 19 |

In Peak, rates change at minutes 20 and 40. Queues and signal state carry over between blocks. Webster uses the planned hourly average of 466.67 vehicles per road, rounded here for display. No controller sees future arrivals.

For headway $H$, $CV=SD(H)/E(H)$. At CV 0.00 every headway is 2 seconds. At CVs 0.15, 0.30 and 0.50, lognormal headways have standard deviations of 0.30, 0.60 and 1.00 seconds, respectively. The [generator](../src/headway_generator.py) uses the following log-scale parameters.

$$
\sigma_{\log}^2=\ln(1+CV^2),\qquad \mu_{\log}=\ln(2)-\frac{\sigma_{\log}^2}{2}
$$

### 4. Signal control

**Webster.** The [fixed plan](../src/webster_controller.py) assumes a nominal saturation flow of 1,800 vehicles per hour of continuous green on each road. Two clearances give 12 seconds of lost time per cycle. The cycle is rounded up to a multiple of 5 seconds, then the available green is split in proportion to the design flows. The same plan applies at all CVs within a scenario.

$$
Y=\frac{q_A+q_B}{1800},\qquad L=12,\qquad C_0=\frac{1.5L+5}{1-Y}
$$

**QR-1 and QR-2.** The [controller](../src/queue_responsive_engine.py) checks both queues every second. Both variants require at least 10 seconds of green and at least one vehicle waiting on the opposing road. Once these conditions hold, both switch if the active queue is empty or green has lasted 60 seconds or more. Green can exceed 60 seconds while the opposing queue is empty.

Only QR-2 adds the following trigger. For example, after 20 seconds with 10 vehicles on green and 15 on red, QR-2 requests yellow while QR-1 continues.

$$
Q_{\mathrm{opposing}}\geq 1.5\,Q_{\mathrm{active}}
$$

### 5. Matched replications

For each [replication](../src/paired_controller_experiment.py), we generated arrivals once per scenario and reused them across controllers and CVs. Each controller started fresh headway streams with the same seeds. Changes in green duration can change the number of samples consumed, so individual vehicles need not receive identical headways.

The replication index $i$ and block index $b$ start at zero. With $s=1000000+100i$, the arrival seeds are $s+2b$ and $s+2b+1$. The headway seeds are $s+10$ and $s+11$. Each matched group uses one Webster run for both comparisons. The CSV run number is $i+1$.

### 6. Outcomes and statistical analysis

**RQ1.** Total time spent (TTS) measures waiting in the modeled queues in vehicle-seconds. Let $N(t)$ be the combined queue length, $T=3600$ seconds and $A$ the total number of arrivals on both roads. For each run, we calculated TTS, time-average queue length and observed delay per arrival.

$$
\mathrm{TTS}=\int_0^T N(t)\,dt,\qquad \bar Q=\frac{\mathrm{TTS}}{T},\qquad \bar d=\frac{\mathrm{TTS}}{A}\quad(A>0)
$$

A vehicle arriving at second 3,590 and still waiting at the end contributes 10 vehicle-seconds. We averaged the per-run delays over runs with arrivals. Throughput counts departures during the hour. The residual queue counts vehicles still waiting on both roads.

**RQ2.** For each QR variant, we subtracted the matched Webster TTS in run $r$. Negative differences favor QR. A positive percentage reduction also favors QR. The percentage uses the two group means.

$$
D_r=\mathrm{TTS}_{QR,r}-\mathrm{TTS}_{W,r},\qquad R=100\frac{\overline{\mathrm{TTS}}_W-\overline{\mathrm{TTS}}_{QR}}{\overline{\mathrm{TTS}}_W}
$$

For mean TTS and mean paired differences, we used approximate 95% intervals with $n=100$. For a paired comparison, $s_x$ is the sample standard deviation of the differences. The intervals apply to individual conditions. Inference about changes across CV levels requires a direct comparison preserving the matched replication indices.

$$
\bar x\pm1.96\frac{s_x}{\sqrt n}
$$

**RQ3.** We estimated the probability that QR accumulates more waiting than Webster within one hour. Ties do not count as worse. We used 95% Wilson intervals with $z=1.96$. For 0 worse outcomes in 100 runs, the interval is approximately 0% to 3.7%.

$$
\hat p=\frac{1}{n}\sum_{r=1}^n\mathbf{1}(D_r>0)
$$

$$
\frac{\hat p+z^2/(2n)\ \pm\ z\sqrt{\hat p(1-\hat p)/n+z^2/(4n^2)}}{1+z^2/n}
$$

### 7. Verification and reproducibility

All 109 existing tests passed. Checks included event ordering, queue discipline, discharge spacing, boundary cases and vehicle conservation. In the final output, each run satisfied arrivals = departures + remaining vehicles. We recomputed the 48 summaries from the 4,800 individual rows, including the paired differences and risk estimates.

Run the following commands from the repository root. The [experiment](../examples/final_comparison_demo.py) writes the two CSVs below. The [plotting script](../examples/plot_final_results.py) reads the summary and creates five figures and a combined PDF. See the [experiment guide](16_final_comparison.md) for field definitions.

```bash
python -m unittest discover -s tests -v
python -m examples.final_comparison_demo
python -m pip install "matplotlib>=3.6"
python -m examples.plot_final_results
```

- `results/final_results.csv`
- `results/final_summary.csv`
- `results/figures/traffic_signal_figures.pdf`

### 8. Scope and limitations

Demand rates and controller settings are synthetic. The model has no finite road storage or spillback. The one-hour results include the empty start and do not measure recovery time separately. The two QR variants were explored after reviewing the pilot. The 50% threshold was a design choice. The experiments establish neither its optimality nor performance at a real intersection.

### Appendix — Pilot studies and sensitivity

Early fixed-time checks used two preset 14-second greens. These coincided with the later Moderate Webster plan. We also examined estimate stability with 30, 100 and 200 replications. The following historical results use the original two-vehicle gap, 30 one-hour runs per CV and mean TTS in vehicle-seconds. They are excluded from the final estimates.

**Stage 13.** Under Moderate demand, Webster excluded exact green-end ties and QR could finish a scheduled departure before yellow. This difference limits interpretation of the pilot.

| CV | Webster mean TTS | Original QR mean TTS | Mean D | 95% CI for mean D | QR worse out of 30 |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 10294.51 | 7603.22 | -2691.30 | [-3014.47, -2368.13] | 0 |
| 0.15 | 9693.03 | 7646.76 | -2046.27 | [-2282.81, -1809.73] | 0 |
| 0.30 | 9763.29 | 7665.87 | -2097.42 | [-2308.67, -1886.16] | 0 |
| 0.50 | 10105.20 | 7738.36 | -2366.84 | [-2568.05, -2165.62] | 0 |

**Stage 14.** The shared inclusive rule replaced both earlier conventions. The 96 tests at this stage passed. The results below use Moderate demand.

| CV | Webster mean TTS | Original QR mean TTS | Mean D | 95% CI for mean D | QR worse out of 30 |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 9275.56 | 7789.30 | -1486.27 | [-1706.63, -1265.90] | 0 |
| 0.15 | 9693.03 | 7991.08 | -1701.95 | [-1952.18, -1451.72] | 0 |
| 0.30 | 9763.29 | 7954.72 | -1808.57 | [-2032.52, -1584.62] | 0 |
| 0.50 | 10105.20 | 8061.36 | -2043.84 | [-2232.70, -1854.98] | 0 |

**Stage 15.** The shared rule was also applied to High and Asymmetric demand. Frequent switching and accumulated clearance time were investigated as possible explanations for the high-demand result. The Asymmetric count at CV 0.15 was verified by rerunning the original pilot.

**High demand**

| CV | Webster mean TTS | Original QR mean TTS | Mean D | 95% CI for mean D | QR worse out of 30 |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 52513.47 | 363954.79 | +311441.32 | [292998.97, 329883.68] | 30 |
| 0.15 | 54828.34 | 471352.33 | +416523.99 | [396892.16, 436155.82] | 30 |
| 0.30 | 55379.83 | 464374.90 | +408995.07 | [386596.60, 431393.54] | 30 |
| 0.50 | 56862.88 | 425753.72 | +368890.84 | [346228.32, 391553.36] | 30 |

**Asymmetric demand**

| CV | Webster mean TTS | Original QR mean TTS | Mean D | 95% CI for mean D | QR worse out of 30 |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 13509.57 | 11559.90 | -1949.67 | [-2273.24, -1626.11] | 0 |
| 0.15 | 13910.80 | 11908.88 | -2001.92 | [-2408.12, -1595.73] | 1 |
| 0.30 | 14237.38 | 12048.74 | -2188.64 | [-2631.46, -1745.82] | 0 |
| 0.50 | 14651.98 | 12347.10 | -2304.88 | [-2787.72, -1822.05] | 0 |

---

## فارسی

### ۱. طرح پژوهش

اثر تغییرپذیری فاصلهٔ زمانی خروج خودروها را بر عملکرد و قابلیت اطمینان کنترل چراغ در یک تقاطع منفرد بررسی کردیم. میانگین فاصلهٔ خروج را در 2 ثانیه ثابت نگه داشتیم و دو مدل واکنش‌گرا به صف، یعنی QR-1 و QR-2، را جداگانه با یک برنامهٔ زمان‌ثابت وبستر مقایسه کردیم. [سه پرسش پژوهش](../README.md#research-questions) بدون تغییر باقی ماندند.

هر شبیه‌سازی با صف‌های خالی و چراغ سبز مسیر A آغاز شد. کل دورهٔ 3,600 ثانیه‌ای را بدون دورهٔ گرم‌سازی بررسی کردیم. طرح آزمایش شامل 4 الگوی تقاضا، 4 سطح ضریب تغییرات، 100 تکرار برای هر ترکیب و 3 کنترل‌کننده بود. در مجموع 1,600 گروه متناظر، 4,800 اجرای شبیه‌سازی و 48 خلاصهٔ آماری به تفکیک کنترل‌کننده به دست آمد.

### ۲. تقاطع و ترتیب رویدادها

مدل شبیه‌سازی رویدادگسسته در پایتون هر خودرو را یک موجودیت مستقل در یکی از دو مسیر متعارض A و B در نظر می‌گیرد. هر مسیر یک صف نقطه‌ای نامحدود دارد و خودروها به ترتیب ورود خدمت می‌گیرند. فهرست رویدادها شامل ورود، خروج، تغییر چراغ و تصمیم‌گیری کنترل‌کنندهٔ واکنش‌گرا به صف است. وضعیت سیستم شامل صف‌ها، فاز جاری، زمان سپری‌شده از سبز و خروج‌های زمان‌بندی‌شده است.

پس از هر سبز، چراغ به مدت 5 ثانیه زرد و سپس به مدت 1 ثانیه در هر دو مسیر قرمز می‌شود. در این فاصله خودرویی عبور نمی‌کند. اگر صف مسیر سبز خالی باشد و فاصلهٔ زمانی لازم رعایت شده باشد، خودروی تازه‌وارد می‌تواند بلافاصله عبور کند. تخلیهٔ صفی که در قرمز منتظر مانده است پس از یک فاصلهٔ خروج جدید آغاز می‌شود و تأخیر اضافی برای شروع حرکت در نظر گرفته نمی‌شود.

هر سه کنترل‌کننده خروجی را که دقیقاً در لحظهٔ پایان سبز رخ دهد، پیش از تغییر فاز ثبت می‌کنند. اگر زمان خروج بعد از پایان سبز باشد، رویداد خروج لغو می‌شود. خودرو جای خود را در صف حفظ می‌کند و در سبز بعدی فاصلهٔ خروج جدیدی می‌گیرد. کنترل‌کننده صرفاً برای تکمیل یک خروج زمان‌بندی‌شده، سبز را تمدید نمی‌کند.

### ۳. تقاضا و فاصلهٔ زمانی خروج

ورود خودروها در دو مسیر با فرایندهای پواسون مستقل تولید شد. برای نرخ ساعتی $q$، میانگین زمان بین دو ورود با توزیع نمایی برابر $3600/q$ ثانیه است. جدول نرخ‌های فرضی تقاضا و زمان‌بندی ثابت حاصل را نشان می‌دهد. در صورت نیاز، زمان‌های سبز در جدول تا دو رقم اعشار گرد شده‌اند.

| تقاضا | مسیر A (خودرو در ساعت) | مسیر B (خودرو در ساعت) | چرخه (ثانیه) | سبز A (ثانیه) | سبز B (ثانیه) |
| --- | ---: | ---: | ---: | ---: | ---: |
| متوسط | 350 | 350 | 40 | 14 | 14 |
| سنگین | 700 | 700 | 105 | 46.5 | 46.5 |
| نامتقارن | 650 | 250 | 50 | 27.44 | 10.56 |
| متغیر با زمان (Peak) | 350 / 700 / 350 | 350 / 700 / 350 | 50 | 19 | 19 |

در سناریوی اوج، نرخ‌ها در دقیقه‌های 20 و 40 تغییر می‌کنند. صف‌ها و وضعیت چراغ بین بازه‌ها حفظ می‌شوند. وبستر از میانگین ساعتی برنامه‌ریزی‌شده برای هر مسیر استفاده می‌کند که مقدار گرد‌شدهٔ آن 466.67 خودرو است. هیچ کنترل‌کننده‌ای به ورودهای آینده دسترسی ندارد.

برای فاصلهٔ خروج $H$ داریم $CV=SD(H)/E(H)$. در ضریب تغییرات 0.00، همهٔ فاصله‌های خروج برابر 2 ثانیه‌اند. در ضرایب تغییرات 0.15، 0.30 و 0.50، فاصله‌های خروج توزیع لگ‌نرمال دارند و انحراف معیار آن‌ها به‌ترتیب 0.30، 0.60 و 1.00 ثانیه است. [مولد فاصلهٔ خروج](../src/headway_generator.py) از پارامترهای زیر در مقیاس لگاریتمی استفاده می‌کند.

$$
\sigma_{\log}^2=\ln(1+CV^2),\qquad \mu_{\log}=\ln(2)-\frac{\sigma_{\log}^2}{2}
$$

### ۴. کنترل چراغ

**وبستر.** [برنامهٔ ثابت](../src/webster_controller.py) جریان اشباع اسمی هر مسیر را 1,800 خودرو در یک ساعت سبز پیوسته فرض می‌کند. دو دورهٔ پاک‌سازی در هر چرخه مجموعاً 12 ثانیه زمان تلف‌شده ایجاد می‌کنند. طول چرخه به مضرب بعدی 5 ثانیه گرد می‌شود و زمان سبز موجود به نسبت جریان‌های طراحی تقسیم می‌شود. در هر سناریو برنامه برای تمام ضرایب تغییرات یکسان است.

$$
Y=\frac{q_A+q_B}{1800},\qquad L=12,\qquad C_0=\frac{1.5L+5}{1-Y}
$$

**مدل‌های QR-1 و QR-2.** [کنترل‌کننده](../src/queue_responsive_engine.py) هر ثانیه هر دو صف را بررسی می‌کند. در هر دو مدل، تغییر فاز به سپری شدن حداقل 10 ثانیه سبز و انتظار حداقل یک خودرو در مسیر مقابل نیاز دارد. پس از تحقق این شرایط، هر دو مدل با خالی شدن صف فعال یا رسیدن زمان سبز به 60 ثانیه یا بیشتر تغییر فاز می‌دهند. تا زمانی که صف مقابل خالی است، سبز می‌تواند بیش از 60 ثانیه ادامه یابد.

فقط مدل QR-2 شرط زیر را نیز بررسی می‌کند. برای مثال، پس از 20 ثانیه با 10 خودرو در مسیر سبز و 15 خودرو در مسیر قرمز، مدل QR-2 درخواست زرد می‌دهد و مدل QR-1 سبز را ادامه می‌دهد.

$$
Q_{\mathrm{opposing}}\geq 1.5\,Q_{\mathrm{active}}
$$

### ۵. تکرارهای جفت‌شده

در هر [تکرار](../src/paired_controller_experiment.py)، ورودها را برای هر سناریو یک بار تولید کردیم و بین کنترل‌کننده‌ها و سطوح ضریب تغییرات مشترک نگه داشتیم. هر کنترل‌کننده جریان‌های تصادفی فاصلهٔ خروج را با بذرهای یکسان از ابتدا آغاز کرد. تفاوت در مدت سبز می‌تواند تعداد نمونه‌های مصرف‌شده را تغییر دهد، بنابراین فاصلهٔ خروج هر خودرو لزوماً در مدل‌ها یکسان نیست.

شمارهٔ تکرار $i$ و شمارهٔ بازه $b$ از صفر آغاز می‌شوند. با تعریف $s=1000000+100i$، بذرهای ورود برابر $s+2b$ و $s+2b+1$ هستند. بذرهای فاصلهٔ خروج برابر $s+10$ و $s+11$ هستند. در هر گروه متناظر، یک اجرای وبستر مبنای هر دو مقایسه است. شمارهٔ تکرار در فایل داده برابر $i+1$ است.

### ۶. شاخص‌های عملکرد و تحلیل آماری

**پرسش ۱.** مجموع زمان سپری‌شده در صف‌ها، انتظار در صف‌های مدل را برحسب خودرو‌ثانیه اندازه می‌گیرد. مجموع طول دو صف را با $N(t)$، افق زمانی را با $T=3600$ ثانیه و تعداد کل ورودها در هر دو مسیر را با $A$ نشان می‌دهیم. برای هر اجرا، مجموع زمان انتظار، میانگین زمانی طول صف و تأخیر مشاهده‌شده به ازای هر ورود را محاسبه کردیم.

$$
\mathrm{TTS}=\int_0^T N(t)\,dt,\qquad \bar Q=\frac{\mathrm{TTS}}{T},\qquad \bar d=\frac{\mathrm{TTS}}{A}\quad(A>0)
$$

خودرویی که در ثانیهٔ 3,590 وارد می‌شود و تا پایان در صف می‌ماند، 10 خودرو‌ثانیه به مجموع انتظار اضافه می‌کند. تأخیرهای هر اجرا را بین اجراهایی که خودرو وارد شده بود میانگین گرفتیم. توان عبور برابر تعداد خروج‌ها در یک ساعت است. صف باقی‌مانده شامل خودروهای منتظر در هر دو مسیر در پایان ساعت است.

**پرسش ۲.** برای هر مدل واکنش‌گرا به صف، در تکرار $r$ مجموع انتظار اجرای متناظر وبستر را از مجموع انتظار آن مدل کم کردیم. اختلاف منفی به نفع مدل واکنش‌گراست. درصد کاهش مثبت نیز به نفع همین مدل است. درصد کاهش از میانگین‌های دو گروه محاسبه می‌شود.

$$
D_r=\mathrm{TTS}_{QR,r}-\mathrm{TTS}_{W,r},\qquad R=100\frac{\overline{\mathrm{TTS}}_W-\overline{\mathrm{TTS}}_{QR}}{\overline{\mathrm{TTS}}_W}
$$

برای میانگین مجموع انتظار و میانگین اختلاف‌های جفت‌شده از بازه‌های اطمینان تقریبی 95 درصد با $n=100$ استفاده کردیم. در مقایسهٔ جفت‌شده، $s_x$ انحراف معیار نمونه‌ای اختلاف‌هاست. هر بازه مختص یک حالت است. استنباط دربارهٔ تغییرات بین سطوح ضریب تغییرات به مقایسهٔ مستقیم با حفظ شمارهٔ تکرارهای متناظر نیاز دارد.

$$
\bar x\pm1.96\frac{s_x}{\sqrt n}
$$

**پرسش ۳.** احتمال بیشتر بودن مجموع انتظار مدل واکنش‌گرا نسبت به وبستر را در یک ساعت برآورد کردیم. تساوی عملکرد ضعیف‌تر محسوب نمی‌شود. از بازه‌های اطمینان 95 درصدی ویلسون با $z=1.96$ استفاده کردیم. برای 0 مورد عملکرد ضعیف‌تر در 100 اجرا، بازه تقریباً از 0 تا 3.7 درصد است.

$$
\hat p=\frac{1}{n}\sum_{r=1}^n\mathbf{1}(D_r>0)
$$

$$
\frac{\hat p+z^2/(2n)\ \pm\ z\sqrt{\hat p(1-\hat p)/n+z^2/(4n^2)}}{1+z^2/n}
$$

### ۷. راستی‌آزمایی و بازتولید نتایج

هر 109 آزمون موجود با موفقیت اجرا شد. بررسی‌ها شامل ترتیب رویدادها، رعایت نوبت صف، فاصلهٔ خروج، حالت‌های مرزی و بقای تعداد خودروها بود. در خروجی نهایی هر اجرا، تعداد ورودی‌ها برابر مجموع خروجی‌ها و خودروهای باقی‌مانده بود. هر 48 خلاصهٔ آماری، از جمله اختلاف‌های جفت‌شده و برآوردهای احتمال، از روی 4,800 ردیف مجزا دوباره محاسبه شد.

دستورهای زیر را از پوشهٔ اصلی پروژه اجرا کنید. [برنامهٔ آزمایش](../examples/final_comparison_demo.py) دو فایل دادهٔ زیر را تولید می‌کند. [برنامهٔ ترسیم](../examples/plot_final_results.py) جدول خلاصه را می‌خواند و پنج نمودار و یک فایل پی‌دی‌اف شامل همهٔ نمودارها می‌سازد. تعریف ستون‌ها در [راهنمای آزمایش](16_final_comparison.md) آمده است.

```bash
python -m unittest discover -s tests -v
python -m examples.final_comparison_demo
python -m pip install "matplotlib>=3.6"
python -m examples.plot_final_results
```

- `results/final_results.csv`
- `results/final_summary.csv`
- `results/figures/traffic_signal_figures.pdf`

### ۸. دامنه و محدودیت‌ها

نرخ‌های تقاضا و تنظیمات کنترل‌کننده‌ها فرضی‌اند. ظرفیت محدود ذخیرهٔ خودرو در مسیر و پس‌زدگی صف در مدل لحاظ نشده‌اند. نتایج یک‌ساعته اثر شروع با صف خالی را در بر می‌گیرند و زمان بازیابی را جداگانه اندازه نمی‌گیرند. دو مدل واکنش‌گرا را پس از مشاهدهٔ نتایج مقدماتی بررسی کردیم. آستانهٔ 50 درصد یک انتخاب طراحی بود. این آزمایش‌ها بهینگی آن یا عملکرد در یک تقاطع واقعی را اثبات نمی‌کنند.

### پیوست — آزمایش‌های مقدماتی و حساسیت

بررسی‌های اولیهٔ زمان‌ثابت از دو سبز از پیش تعیین‌شدهٔ 14 ثانیه‌ای استفاده کردند که با برنامهٔ بعدی وبستر در تقاضای متوسط یکسان بود. پایداری برآوردها را نیز با 30، 100 و 200 تکرار بررسی کردیم. نتایج تاریخی زیر مربوط به شرط اولیهٔ اختلاف دو خودرو و 30 اجرای یک‌ساعته در هر سطح ضریب تغییرات است. میانگین انتظار برحسب خودرو‌ثانیه گزارش شده است. این داده‌ها در برآوردهای نهایی وارد نشده‌اند.

**مرحلهٔ ۱۳.** در تقاضای متوسط، وبستر خروج دقیقاً در پایان سبز را نمی‌پذیرفت و کنترل‌کنندهٔ واکنش‌گرا می‌توانست خروج زمان‌بندی‌شده را پیش از زرد تکمیل کند. این تفاوت تفسیر نتایج مقدماتی را محدود می‌کند.

| ضریب تغییرات | میانگین انتظار وبستر | میانگین انتظار مدل اولیه | میانگین اختلاف | بازهٔ اطمینان 95 درصدی میانگین اختلاف | موارد ضعیف‌تر از 30 اجرا |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 10294.51 | 7603.22 | -2691.30 | [-3014.47, -2368.13] | 0 |
| 0.15 | 9693.03 | 7646.76 | -2046.27 | [-2282.81, -1809.73] | 0 |
| 0.30 | 9763.29 | 7665.87 | -2097.42 | [-2308.67, -1886.16] | 0 |
| 0.50 | 10105.20 | 7738.36 | -2366.84 | [-2568.05, -2165.62] | 0 |

**مرحلهٔ ۱۴.** قاعدهٔ مشترک پذیرش خروج در لحظهٔ پایان سبز جایگزین هر دو روش قبلی شد. هر 96 آزمون این مرحله موفق بود. نتایج زیر مربوط به تقاضای متوسط است.

| ضریب تغییرات | میانگین انتظار وبستر | میانگین انتظار مدل اولیه | میانگین اختلاف | بازهٔ اطمینان 95 درصدی میانگین اختلاف | موارد ضعیف‌تر از 30 اجرا |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 9275.56 | 7789.30 | -1486.27 | [-1706.63, -1265.90] | 0 |
| 0.15 | 9693.03 | 7991.08 | -1701.95 | [-1952.18, -1451.72] | 0 |
| 0.30 | 9763.29 | 7954.72 | -1808.57 | [-2032.52, -1584.62] | 0 |
| 0.50 | 10105.20 | 8061.36 | -2043.84 | [-2232.70, -1854.98] | 0 |

**مرحلهٔ ۱۵.** قاعدهٔ مشترک در تقاضای سنگین و نامتقارن نیز به کار رفت. تغییر مکرر فاز و مجموع زمان پاک‌سازی به‌عنوان توضیح‌های احتمالی نتیجهٔ تقاضای سنگین بررسی شدند. تعداد موارد عملکرد ضعیف‌تر در تقاضای نامتقارن با ضریب تغییرات 0.15 با اجرای دوبارهٔ آزمایش مقدماتی اولیه بررسی شد.

**تقاضای سنگین**

| ضریب تغییرات | میانگین انتظار وبستر | میانگین انتظار مدل اولیه | میانگین اختلاف | بازهٔ اطمینان 95 درصدی میانگین اختلاف | موارد ضعیف‌تر از 30 اجرا |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 52513.47 | 363954.79 | +311441.32 | [292998.97, 329883.68] | 30 |
| 0.15 | 54828.34 | 471352.33 | +416523.99 | [396892.16, 436155.82] | 30 |
| 0.30 | 55379.83 | 464374.90 | +408995.07 | [386596.60, 431393.54] | 30 |
| 0.50 | 56862.88 | 425753.72 | +368890.84 | [346228.32, 391553.36] | 30 |

**تقاضای نامتقارن**

| ضریب تغییرات | میانگین انتظار وبستر | میانگین انتظار مدل اولیه | میانگین اختلاف | بازهٔ اطمینان 95 درصدی میانگین اختلاف | موارد ضعیف‌تر از 30 اجرا |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 13509.57 | 11559.90 | -1949.67 | [-2273.24, -1626.11] | 0 |
| 0.15 | 13910.80 | 11908.88 | -2001.92 | [-2408.12, -1595.73] | 1 |
| 0.30 | 14237.38 | 12048.74 | -2188.64 | [-2631.46, -1745.82] | 0 |
| 0.50 | 14651.98 | 12347.10 | -2304.88 | [-2787.72, -1822.05] | 0 |
