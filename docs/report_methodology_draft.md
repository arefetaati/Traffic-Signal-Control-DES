# Research Report Draft — Simulation Methodology and Fixed-Time Design

**Status:** Working academic report draft. Stage 13 historical comparison results and Stage 14 agreed shared-boundary methodology are documented. The user verified all 96 Stage 14 tests and the shared-rule pilot's results have been recorded; final validated conclusions remain pending.

## English

### 1. Discrete-Event Simulation Framework

We developed a Python discrete-event simulation (DES) of an isolated, two-phase signalized intersection with two conflicting approaches, A and B. Vehicles are entities. Each approach has a first-in, first-out (FIFO), unbounded point queue. Events include vehicle arrivals, completed departures, and traffic-signal phase changes. The model tracks the active phase, queue contents, scheduled departures, elapsed time, and vehicle-level exit times. An event list processes events in chronological order.

Total time spent (TTS), the primary performance measure, is the integral of the total number of waiting vehicles over the simulation horizon. Vehicles remaining at the end contribute waiting time up to the horizon, rather than being discarded. TTS therefore represents time spent in the modeled queues, not full intersection travel time.

### 2. Vehicle Arrival and Discharge Models

The initial stationary scenarios use independent Poisson arrival processes on A and B. Arrival rates are specified in vehicles per hour; exponential interarrival times are generated using seeded pseudo-random streams.

The theoretical mean discharge headway is 2 seconds. We examine CV values of 0, 0.15, 0.30, and 0.50. CV = 0 uses constant 2-second headways. Positive CV values use lognormal distributions with the same theoretical mean but different dispersions.

A car reaching an empty green queue may depart immediately if the required spacing from the preceding departure has elapsed. A queued car must satisfy its sampled headway. An incomplete departure at green termination is canceled; on a later green the car uses a **fresh** headway. The model does not carry partial service across red.

### 3. Fixed-Time and Queue-Responsive Controllers

The first fixed-time pilot used preassigned 14-second greens for both approaches with 5-second yellow and 1-second all-red intervals per phase. This was initially a verification benchmark, not an independently derived Webster plan.

The fixed-time design is now computed from predeclared scenario demand using the approximate Webster formula `C0 = (1.5L + 5)/(1 - Y)`, where `Y = q_A/s_A + q_B/s_B`. The current prototype assumes nominal saturation flows `s_A = s_B = 1800 vehicles/hour`, total cycle lost time `L = 12 seconds` equal to both modeled clearance intervals, and no additional startup lost time. The cycle is rounded upward to a multiple of five seconds. The remaining displayed green is divided in proportion to the two critical flow ratios. These are simplifying assumptions that require further methodological assessment.

For design demands (A, B) of (350, 350), (700, 700), and (650, 250) vehicles/hour, respectively, the resulting cycle lengths are 40, 105, and 50 seconds. The green splits (A, B) are (14, 14), (46.5, 46.5), and approximately (27.44, 10.56) seconds. The 14-second pilot happens to coincide with this provisional Webster result for moderate balanced demand; this coincidence does not turn all earlier fixed-time experiments into a general Webster comparison.

The Queue-Responsive (QR) pilot checks both queues once per second, uses a 10-second minimum green, a 60-second conditional maximum threshold, and a two-vehicle opposing-queue difference threshold. It does not switch while the opposing queue is empty. If a change is requested during a scheduled departure, that departure is completed before yellow begins. The QR design remains preliminary.

### 4. Verification, Pilot Studies, and Sensitivity

We checked deterministic vehicle examples, queue conservation, headway generation, event ties, idle-queue departures, and the area-under-queue calculation of TTS. Repeated fixed-time pilot runs with 30, 100, and 200 replications examined the stability of estimated mean TTS, sample standard deviation, and approximate confidence intervals.

A strict versus inclusive green-end experiment demonstrated that exact departure-time ties can substantially affect the deterministic-headway case. The study therefore records this as a modeling sensitivity, rather than attributing every performance difference to headway variability. The original strict ordering and restart-only headway rule remain the baseline. The proposed pause-and-resume discharge convention was not adopted.

The present confidence intervals use `mean ± 1.96 × sample_SD / sqrt(n)` as a pilot normal approximation. A Student-t interval and assumption checks should be considered for the final analysis. Software verification is not equivalent to validation with observed intersection data; no field validation is claimed.

### 5. Planned Comparative Experiments

The main study will compare Webster-style fixed-time and QR controllers under four demand scenarios and four headway CV levels. With two controllers, this gives 32 experimental design conditions. Paired independent replications will reuse the same arrival realization within each controller pair and produce new arrivals in each subsequent replication.

The time-varying scenario needs a predeclared offline fixed-time design rule, as well as a specified demand profile and observation horizon. Final outcomes will include TTS, remaining queue, throughput, distributional variability, confidence intervals, and the probability that QR TTS exceeds Webster TTS. No final superiority claim is made before these comparisons.

### 6. Initial Paired Controller Comparison — Moderate Demand (Stage 13)

The initial paired experiment evaluates Webster-style fixed-time control against Queue-Responsive (QR) control under moderate stationary demand of 350 vehicles/hour on each approach. The predeclared Webster plan uses a 40-second cycle with 14-second displayed green on each approach, while QR observes the simulated queues and changes phases according to its proposed decision rule.

For each replication, a single seeded Poisson arrival realization is supplied identically to both controllers. The theoretical mean headway and CV match across controllers, with separate seeded headway generator instances because the controllers can consume different numbers of samples. We study CV values of 0, 0.15, 0.30, and 0.50, initially with 30 replications of a 3600-second horizon per condition.

For each matched replication, the primary comparison is `D = TTS_QR - TTS_Webster`. Negative differences favor QR; positive differences favor Webster. The pilot estimates the mean paired difference and its approximate 95% confidence interval based on the sample standard deviation of these differences. We also count the fraction of runs where QR has greater TTS than Webster as a preliminary empirical reliability indicator.

These results must be interpreted cautiously. The Webster engine uses a strict green-end rule while QR completes a previously scheduled departure before switching, so their service assumptions are not yet fully matched. The deterministic CV=0 case is particularly sensitive to green-ending ties. The user executed the Stage 13 pilot in PyCharm and confirmed that all nine experiment tests passed. The console output gave the following results, for 30 one-hour replications per CV (TTS in vehicle-seconds):

| CV | Webster mean TTS | QR mean TTS | Mean D (QR - Webster) | Approximate 95% CI of mean D | QR worse / 30 |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 10294.51 | 7603.22 | -2691.30 | [-3014.47, -2368.13] | 0 |
| 0.15 | 9693.03 | 7646.76 | -2046.27 | [-2282.81, -1809.73] | 0 |
| 0.30 | 9763.29 | 7665.87 | -2097.42 | [-2308.67, -1886.16] | 0 |
| 0.50 | 10105.20 | 7738.36 | -2366.84 | [-2568.05, -2165.62] | 0 |

These preliminary results correspond to average QR TTS reductions of approximately 26.1%, 21.1%, 21.5%, and 23.4% relative to Webster, respectively. The four approximate intervals for the mean paired difference are negative, and none of the 30 replications at each CV produced a larger QR TTS. These are **pilot observations only**, not an established causal advantage or an estimated zero probability of QR underperformance. The asymmetric handling of already-scheduled departures at phase termination, the strict green boundary in Webster, and the deterministic-headway sensitivity must be addressed before interpreting comparative controller superiority.

### 7. Shared Inclusive Green-End Rule (Stage 14)

Following the initial paired pilot, we identified a methodological difference between the two simulation engines. The historical Webster pilot used a strict green-ending boundary, whereas the earlier QR policy could delay yellow until an already-scheduled later departure was completed. These inconsistent service-completion conventions could bias controller comparisons.

For the revised comparison we specified a **shared inclusive, non-extending green-end rule**. A departure completed before or exactly at the chosen end of green is permitted. Any departure scheduled after that instant is canceled, with the vehicle retained in its FIFO queue. When the approach next receives green, a fresh discharge headway is sampled rather than resuming interrupted progress. Neither controller can extend its chosen green solely to accommodate a departure scheduled for a later time. The Webster plan continues to use fixed durations determined before traffic is realized, while QR still determines when to end green by examining the queues once per second.

The earlier Stage 13 numerical results (with strict Webster and a completing-service QR controller) are retained as a historical sensitivity baseline. **They cannot be treated as outcomes of the revised common-rule experiment.** The user verified the revised Stage 14 program by running all **96 tests successfully** in PyCharm (Ran 96 tests; OK). In the revised 30-replication moderate-demand comparison, mean Webster TTS was 9275.56, 9693.03, 9763.29, and 10105.20 vehicle-seconds at CVs 0, 0.15, 0.30, and 0.50; QR means were 7789.30, 7991.08, 7954.72, and 8061.36 respectively. The corresponding mean paired differences (QR minus Webster) were -1486.27, -1701.95, -1808.57, and -2043.84 vehicle-seconds, with approximate 95% confidence intervals [-1706.63, -1265.90], [-1952.18, -1451.72], [-2032.52, -1584.62], and [-2232.70, -1854.98]. No QR-worse outcomes were observed within the 30 replications at any CV, which does **not** imply that the true probability is zero. These are preliminary results from a synthetic model, not field-validated evidence. The shared rule improves methodological consistency, but its realism and sensitivity to the one-second QR decision interval still warrant further examination.

### 8. High and Asymmetric Demand Extension (Stage 15)

The comparative study was extended from moderate demand to two additional **stationary** scenarios: High demand with 700 vehicles/hour on each approach and Asymmetric demand with 650 vehicles/hour on A and 250 vehicles/hour on B. Using the same provisional Webster assumptions as Stage 12, the predetermined High plan has a 105-second cycle and two 46.5-second greens, while the Asymmetric plan has a 50-second cycle with approximately 27.44 seconds on A and 10.56 seconds on B.

The Stage 14 inclusive, non-extending green-end convention remains unchanged for both controllers. At each CV level (0, 0.15, 0.30 and 0.50), 30 independent one-hour replications are proposed per scenario, with shared arrivals within each controller pair. For each condition, we will calculate the controller-specific mean TTS, the mean of the within-replication difference `TTS_QR - TTS_Webster`, an approximate 95% confidence interval for that mean difference, and the frequency of runs where QR has higher TTS.

The user executed the Stage 15 comparisons and confirmed the complete suite of **109 tests passed**. For High demand, the mean Webster/QR TTS pairs (vehicle-seconds) for CV 0, 0.15, 0.30, and 0.50 were respectively (52513.47, 363954.79), (54828.34, 471352.33), (55379.83, 464374.90), and (56862.88, 425753.72). The corresponding paired mean differences (QR minus Webster) were +311441.32, +416523.99, +408995.07, and +368890.84, each with QR worse in all 30 observed replications. For Asymmetric demand, the mean Webster/QR TTS pairs were (13509.57, 11559.90), (13910.80, 11908.88), (14237.38, 12048.74), and (14651.98, 12347.10). The paired mean differences were -1949.67, -2001.92, -2188.64, and -2304.88, each with QR worse in none of the 30 observed replications. Full paired confidence intervals are preserved in the Stage 15 experimental documentation.

This large demand-dependent reversal is a substantial pilot observation, not yet evidence of a universal controller effect. Frequent QR phase switching and its accumulated clearance time may contribute to severe congestion under high balanced demand; the project now includes a signal-timing and residual-queue diagnostic for testing that hypothesis. The outputs and initial-condition, horizon, and controller-parameter sensitivities require additional evaluation before final conclusions. In this study, comparing the demand scenarios will help assess whether the observed effect of headway variability on relative controller performance depends on traffic intensity and directional imbalance. All design rates and controller thresholds remain hypothetical and should not be presented as field-validated parameters.

## فارسی

### ۱. چارچوب شبیه‌سازی رویدادگسسته

ما یک شبیه‌سازی رویدادگسسته با پایتون برای تقاطعی منفرد، با دو فاز چراغ و دو مسیر متعارض A و B توسعه دادیم. خودروها موجودیت‌های مدل هستند. هر مسیر یک صف نقطه‌ای نامحدود با ترتیب ورود و خروج یکسان دارد. رویدادها شامل ورود خودرو، تکمیل خروج و تغییر فاز چراغ هستند. مدل فاز فعال، محتوای صف‌ها، خروج‌های برنامه‌ریزی‌شده، زمان سپری‌شده و زمان خروج هر خودرو را نگه می‌دارد. فهرست رویدادها، رویدادها را به ترتیب زمانی پردازش می‌کند.

زمان کل سپری‌شده یا TTS، معیار اصلی عملکرد، برابر انتگرال تعداد کل خودروهای منتظر طی افق شبیه‌سازی است. خودروهای باقی‌مانده در پایان نیز تا همان لحظه در محاسبه زمان انتظار مشارکت دارند و حذف نمی‌شوند. بنابراین TTS زمان سپری‌شده در صف‌های مدل است، نه کل زمان سفر از تقاطع.

### ۲. مدل‌های ورود و تخلیه خودرو

سناریوهای ایستای اولیه از فرایندهای ورود پواسون مستقل در مسیرهای A و B استفاده می‌کنند. نرخ ورود برحسب خودرو در ساعت تعیین می‌شود و فاصله‌های زمانی ورود با توزیع نمایی و جریان‌های شبه‌تصادفی دارای بذر مشخص تولید می‌شوند.

میانگین نظری فاصله زمانی خروج خودروها ۲ ثانیه است. مقادیر CV برابر ۰، ۰٫۱۵، ۰٫۳۰ و ۰٫۵۰ بررسی می‌شوند. برای CV برابر صفر، فاصله خروج همواره ۲ ثانیه است. برای CVهای مثبت، از توزیع‌های لگ‌نرمال با میانگین نظری یکسان و پراکندگی متفاوت استفاده می‌شود.

خودرویی که هنگام سبز بودن چراغ به صف خالی برسد، در صورت رعایت فاصله لازم از خروج قبلی، می‌تواند بلافاصله عبور کند. خودروی موجود در صف باید فاصله خروج نمونه‌گیری‌شده را رعایت کند. اگر خروجی تا پایان سبز تکمیل نشود، لغو خواهد شد و خودرو در سبز بعدی یک فاصله خروج **تازه** دریافت می‌کند. مدل بخشی از سرویس را از یک چراغ قرمز به چراغ سبز بعدی منتقل نمی‌کند.

### ۳. کنترلرهای زمان‌ثابت و واکنش‌گرا به صف

اولین آزمایش زمان‌ثابت از سبز ۱۴ ثانیه‌ای ازپیش‌تعیین‌شده برای هر دو مسیر، زرد ۵ ثانیه‌ای و تمام‌قرمز ۱ ثانیه‌ای پس از هر فاز استفاده کرد. این طرح ابتدا مبنایی برای بررسی صحت مدل بود، نه یک برنامه مستقل محاسبه‌شده با روش Webster.

اکنون طراحی زمان‌ثابت با استفاده از تقاضای ازپیش‌تعیین‌شده هر سناریو و فرمول تقریبی Webster یعنی `C0 = (1.5L + 5)/(1 - Y)` محاسبه می‌شود که در آن `Y = q_A/s_A + q_B/s_B` است. نمونه اولیه، جریان اشباع اسمی هر مسیر را ۱۸۰۰ خودرو در ساعت، مجموع زمان تلف‌شده سیکل را ۱۲ ثانیه برابر دو بازه تخلیه و زمان تلف‌شده اضافی شروع حرکت را صفر فرض می‌کند. طول سیکل رو به بالا و به مضرب پنج ثانیه گرد می‌شود. زمان سبز نمایشی باقی‌مانده متناسب با نسبت جریان‌های بحرانی بین دو مسیر تقسیم می‌شود. این فرضیات ساده‌ساز هستند و به ارزیابی روش‌شناختی بیشتر نیاز دارند.

برای تقاضاهای طراحی (A, B) به‌ترتیب برابر (۳۵۰، ۳۵۰)، (۷۰۰، ۷۰۰) و (۶۵۰، ۲۵۰) خودرو در ساعت، طول سیکل‌ها برابر ۴۰، ۱۰۵ و ۵۰ ثانیه می‌شوند. تقسیم سبز (A, B) به‌ترتیب برابر (۱۴، ۱۴)، (۴۶٫۵، ۴۶٫۵) و تقریباً (۲۷٫۴۴، ۱۰٫۵۶) ثانیه است. آزمایش اولیه ۱۴ ثانیه‌ای اتفاقاً با نتیجه مقدماتی Webster برای تقاضای متعادل متوسط منطبق می‌شود؛ این انطباق به معنای تبدیل تمام آزمایش‌های قدیمی زمان‌ثابت به مقایسه عمومی Webster نیست.

نمونه اولیه کنترلر واکنش‌گرا به صف، هر ثانیه هر دو صف را بررسی می‌کند، حداقل سبز ۱۰ ثانیه، آستانه حداکثر مشروط ۶۰ ثانیه و آستانه اختلاف صف مقابل برابر ۲ خودرو دارد. وقتی صف مقابل خالی باشد، تغییر فاز انجام نمی‌دهد. اگر حین یک خروج برنامه‌ریزی‌شده درخواست تغییر صادر شود، آن خروج قبل از شروع زرد تکمیل می‌شود. طراحی این کنترلر همچنان مقدماتی است.

### ۴. بررسی صحت، آزمایش‌های اولیه و حساسیت

ما مثال‌های قطعی خودروها، بقای تعداد خودرو در صف، تولید فاصله‌های خروج، برابری زمان رویدادها، عبور هنگام خالی بودن صف و محاسبه TTS با مساحت زیر نمودار صف را بررسی کردیم. اجرای تکراری آزمایش زمان‌ثابت با ۳۰، ۱۰۰ و ۲۰۰ تکرار، پایداری تخمین میانگین TTS، انحراف معیار نمونه و بازه‌های اطمینان تقریبی را بررسی کرد.

آزمایش پایان سبز با قوانین سخت‌گیرانه و مجاز بودن خروج در لحظه مرزی نشان داد تساوی دقیق زمان خروج با پایان سبز می‌تواند بر حالت فاصله خروج قطعی تأثیر زیادی داشته باشد. بنابراین این مسئله را یک حساسیت مدل‌سازی ثبت می‌کنیم و تمام اختلاف‌های عملکرد را به تغییرپذیری فاصله خروج نسبت نمی‌دهیم. ترتیب سخت‌گیرانه اولیه و قانون شروع مجدد سرویس، مبنای مدل باقی می‌مانند. روش پیشنهادی توقف و ادامه سرویس پذیرفته نشد.

بازه‌های اطمینان فعلی از رابطه `mean ± 1.96 × sample_SD / sqrt(n)` به‌عنوان تقریب نرمال آزمایش اولیه استفاده می‌کنند. برای تحلیل نهایی باید بازه مبتنی بر توزیع t استیودنت و بررسی فرضیات در نظر گرفته شود. بررسی صحت نرم‌افزار معادل اعتبارسنجی با داده مشاهده‌شده تقاطع نیست و ادعای اعتبارسنجی میدانی نداریم.

### ۵. آزمایش‌های مقایسه‌ای برنامه‌ریزی‌شده

پژوهش اصلی، کنترلر زمان‌ثابت مبتنی بر Webster و کنترلر واکنش‌گرا به صف را در چهار سناریوی تقاضا و چهار سطح CV مقایسه خواهد کرد. با دو کنترلر، ۳۲ وضعیت آزمایشی خواهیم داشت. تکرارهای مستقل جفت‌شده، در هر جفت کنترلر از یک نمونه ورود یکسان استفاده می‌کنند و در تکرار بعدی ورودهای تازه تولید می‌شوند.

برای سناریوی تقاضای متغیر با زمان، باید قانون طراحی آفلاین و ازپیش‌تعیین‌شده کنترلر زمان‌ثابت، نمایه تقاضا و افق مشاهده مشخص شوند. خروجی‌های نهایی شامل TTS، صف باقی‌مانده، توان عبوری، تغییرپذیری توزیعی، بازه‌های اطمینان و احتمال بیشترشدن TTS کنترلر QR نسبت به Webster خواهند بود. پیش از این مقایسه‌ها هیچ ادعای نهایی درباره برتری یک کنترلر مطرح نمی‌شود.

### ۶. مقایسه جفت‌شده اولیه کنترلرها — تقاضای متوسط (مرحله ۱۳)

آزمایش جفت‌شده اولیه، کنترل زمان‌ثابت مبتنی بر Webster را در شرایط تقاضای ایستای متوسط، برابر با ۳۵۰ خودرو در ساعت برای هر مسیر، با کنترلر واکنش‌گرا به صف مقایسه می‌کند. برنامه Webster که از پیش طراحی شده است، سیکل ۴۰ ثانیه‌ای و سبز نمایشی ۱۴ ثانیه‌ای در هر مسیر دارد؛ در مقابل، کنترلر QR صف‌های شبیه‌سازی‌شده را مشاهده می‌کند و فازها را بر اساس قانون تصمیم‌گیری پیشنهادی تغییر می‌دهد.

در هر تکرار، یک نمونه ورود پواسون دارای بذر مشخص و یکسان به هر دو کنترلر داده می‌شود. میانگین نظری فاصله خروج و CV در هر دو کنترلر یکسان است، اما از دو نمونه‌ساز جداگانه با بذرهای متناظر استفاده می‌شود؛ زیرا کنترلرها ممکن است تعداد متفاوتی از نمونه‌ها را مصرف کنند. مقادیر CV برابر ۰، ۰٫۱۵، ۰٫۳۰ و ۰٫۵۰ بررسی می‌شوند و در آزمایش اولیه، برای هر وضعیت ۳۰ تکرار با افق ۳۶۰۰ ثانیه‌ای اجرا می‌شود.

برای هر تکرار جفت‌شده، معیار اصلی مقایسه `D = TTS_QR - TTS_Webster` است. اختلاف منفی به نفع QR و اختلاف مثبت به نفع Webster است. در آزمایش اولیه، میانگین اختلاف‌های جفت‌شده و بازه اطمینان تقریبی ۹۵ درصد بر اساس انحراف معیار نمونه این اختلاف‌ها تخمین زده می‌شود. همچنین سهم تکرارهایی که در آن‌ها TTS کنترلر QR از Webster بیشتر است، به‌عنوان یک شاخص تجربی اولیه از قابلیت اطمینان ثبت می‌شود.

تفسیر این نتایج نیازمند احتیاط است. موتور Webster قانون سخت‌گیرانه پایان سبز را به کار می‌برد، درحالی‌که QR خروج ازپیش‌برنامه‌ریزی‌شده را قبل از تغییر فاز تکمیل می‌کند؛ بنابراین فرضیات سرویس دو موتور هنوز کاملاً یکسان نیستند. حالت قطعی CV برابر صفر به‌ویژه به برابری زمان خروج با پایان سبز حساس است. کاربر آزمایش اولیه مرحله ۱۳ را در PyCharm اجرا کرد و موفقیت هر ۹ تست این آزمایش را تأیید کرد. خروجی برنامه برای هر CV با ۳۰ تکرار یک‌ساعته، نتایج زیر را نشان داد (واحد TTS: خودرو-ثانیه):

| CV | میانگین TTS وبستر | میانگین TTS کنترلر QR | میانگین D (QR - Webster) | بازه اطمینان تقریبی ۹۵٪ میانگین D | تعداد عملکرد ضعیف‌تر QR از ۳۰ |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 10294.51 | 7603.22 | -2691.30 | [-3014.47, -2368.13] | 0 |
| 0.15 | 9693.03 | 7646.76 | -2046.27 | [-2282.81, -1809.73] | 0 |
| 0.30 | 9763.29 | 7665.87 | -2097.42 | [-2308.67, -1886.16] | 0 |
| 0.50 | 10105.20 | 7738.36 | -2366.84 | [-2568.05, -2165.62] | 0 |

این نتایج مقدماتی به‌ترتیب با کاهش میانگین TTS در QR نسبت به وبستر به میزان تقریبی ۲۶٫۱٪، ۲۱٫۱٪، ۲۱٫۵٪ و ۲۳٫۴٪ متناظر هستند. چهار بازه اطمینان تقریبی برای میانگین اختلاف جفت‌شده منفی‌اند و در هیچ‌یک از ۳۰ تکرار هر CV، مقدار TTS کنترلر QR از وبستر بیشتر نبوده است. این ارقام **صرفاً مشاهدات آزمایش اولیه** هستند؛ نه اثبات مزیت علّی کنترلر و نه تخمین احتمال صفر برای عملکرد ضعیف‌تر QR. پیش از تفسیر برتری کنترلرها باید تفاوت نحوه تکمیل خروج‌های برنامه‌ریزی‌شده هنگام تغییر فاز، قانون سخت‌گیرانه پایان سبز در وبستر و حساسیت حالت فاصله خروج قطعی بررسی شود.

### ۷. قانون مشترک پایان سبز با خروج مجاز در لحظه مرزی (مرحله ۱۴)

پس از آزمایش مقایسه‌ای اولیه، یک تفاوت روش‌شناختی بین دو موتور شبیه‌سازی شناسایی شد. آزمایش اولیه وبستر از قانون سخت‌گیرانه پایان سبز استفاده می‌کرد؛ در مقابل، سیاست قبلی QR می‌توانست شروع زرد را تا تکمیل خروج برنامه‌ریزی‌شده برای زمان آینده عقب بیندازد. این تفاوت در قرارداد تکمیل سرویس می‌توانست مقایسه کنترلرها را تحت تأثیر قرار دهد.

برای مقایسه اصلاح‌شده، **قانون مشترک پایان سبز با مجاز بودن خروج در لحظه مرزی و بدون تمدید سبز** تعیین شد. خروجی که قبل از پایان سبز یا دقیقاً در همان لحظه تکمیل شود، مجاز است. هر خروج برنامه‌ریزی‌شده برای بعد از آن لحظه لغو می‌شود و خودرو در صف ورود و خروج به‌ترتیب خود باقی می‌ماند. هنگامی که مسیر دوباره سبز شود، فاصله خروج تازه نمونه‌گیری می‌شود و پیشرفت سرویس ناتمام ادامه داده نمی‌شود. هیچ‌کدام از کنترلرها مجاز نیستند صرفاً برای تکمیل خروجی که برای زمان آینده برنامه‌ریزی شده، سبز انتخاب‌شده را تمدید کنند. برنامه وبستر همچنان زمان‌های ثابت تعیین‌شده پیش از مشاهده ترافیک را به کار می‌برد و QR نیز با بررسی صف‌ها در هر ثانیه، زمان پایان سبز را تعیین می‌کند.

نتایج عددی قبلی مرحله ۱۳ (وبستر سخت‌گیرانه و QR با تکمیل سرویس قبلی) به‌عنوان مبنای تاریخی تحلیل حساسیت حفظ می‌شوند. **این نتایج نباید به‌عنوان خروجی آزمایش اصلاح‌شده با قانون مشترک تفسیر شوند.** کاربر نسخه اصلاح‌شده مرحله ۱۴ را در PyCharm اجرا و موفقیت **هر ۹۶ تست** را تأیید کرد (Ran 96 tests; OK). در مقایسه اصلاح‌شده با ۳۰ تکرار برای تقاضای متوسط، میانگین TTS وبستر به‌ترتیب برای CVهای ۰، ۰٫۱۵، ۰٫۳۰ و ۰٫۵۰ برابر 9275.56، 9693.03، 9763.29 و 10105.20 خودرو-ثانیه بود؛ میانگین‌های QR به‌ترتیب 7789.30، 7991.08، 7954.72 و 8061.36 به دست آمد. میانگین اختلاف‌های جفت‌شده (QR منهای وبستر) به‌ترتیب -1486.27، -1701.95، -1808.57 و -2043.84 خودرو-ثانیه و بازه‌های اطمینان تقریبی ۹۵ درصد به‌ترتیب [-1706.63, -1265.90]، [-1952.18, -1451.72]، [-2032.52, -1584.62] و [-2232.70, -1854.98] بودند. در هیچ‌کدام از ۳۰ تکرار هر CV عملکرد ضعیف‌تر QR مشاهده نشد، اما این به معنی صفر بودن احتمال واقعی نیست. این نتایج مقدماتی و مربوط به مدل مصنوعی هستند و اعتبارسنجی میدانی محسوب نمی‌شوند. قانون مشترک، سازگاری روش‌شناختی را بهتر می‌کند؛ بااین‌حال، واقع‌گرایی آن و حساسیت به فاصله یک‌ثانیه‌ای تصمیم‌گیری QR هنوز نیازمند بررسی بیشتر است.

### ۸. گسترش آزمایش به تقاضای بالا و نامتقارن (مرحله ۱۵)

مطالعه مقایسه‌ای از تقاضای متوسط به دو سناریوی **ایستای** دیگر گسترش یافت: تقاضای بالا با ۷۰۰ خودرو در ساعت برای هر مسیر و تقاضای نامتقارن با ۶۵۰ خودرو در ساعت در A و ۲۵۰ خودرو در ساعت در B. با همان فرضیات مقدماتی Webster در مرحله ۱۲، برنامه ازپیش‌تعیین‌شده سناریوی بالا دارای سیکل ۱۰۵ ثانیه‌ای و دو سبز ۴۶٫۵ ثانیه‌ای است؛ برنامه سناریوی نامتقارن سیکل ۵۰ ثانیه‌ای، سبز تقریبی ۲۷٫۴۴ ثانیه‌ای در A و ۱۰٫۵۶ ثانیه‌ای در B دارد.

قانون مشترک مرحله ۱۴، یعنی مجاز بودن خروج در لحظه مرزی بدون تمدید سبز، برای هر دو کنترلر بدون تغییر باقی می‌ماند. در هر سطح CV (۰، ۰٫۱۵، ۰٫۳۰ و ۰٫۵۰)، برای هر سناریو ۳۰ تکرار مستقل یک‌ساعته با ورودهای یکسان در هر جفت کنترلر پیشنهاد شده است. برای هر وضعیت، میانگین TTS هر کنترلر، میانگین اختلاف درون‌تکراری `TTS_QR - TTS_Webster`، بازه اطمینان تقریبی ۹۵ درصد برای میانگین اختلاف و فراوانی تکرارهایی که QR دارای TTS بیشتری است محاسبه خواهد شد.

کاربر مقایسه‌های مرحله ۱۵ را اجرا کرد و موفقیت مجموعه کامل **۱۰۹ تست** را تأیید کرد. برای تقاضای بالا، زوج میانگین‌های TTS وبستر و QR (خودرو-ثانیه) در CVهای ۰، ۰٫۱۵، ۰٫۳۰ و ۰٫۵۰ به‌ترتیب برابر (52513.47, 363954.79)، (54828.34, 471352.33)، (55379.83, 464374.90) و (56862.88, 425753.72) بودند. میانگین اختلاف‌های جفت‌شده (QR منهای وبستر) به‌ترتیب +311441.32، +416523.99، +408995.07 و +368890.84 بود و در هر چهار حالت QR در تمام ۳۰ تکرار مشاهده‌شده عملکرد ضعیف‌تری داشت. برای تقاضای نامتقارن، زوج میانگین‌های TTS وبستر و QR به‌ترتیب برابر (13509.57, 11559.90)، (13910.80, 11908.88)، (14237.38, 12048.74) و (14651.98, 12347.10) بودند. میانگین اختلاف‌های جفت‌شده به‌ترتیب -1949.67، -2001.92، -2188.64 و -2304.88 بود و QR در هیچ‌یک از ۳۰ تکرار مشاهده‌شده هر حالت عملکرد ضعیف‌تری نداشت. بازه‌های اطمینان جفت‌شده کامل در مستندات آزمایش مرحله ۱۵ حفظ شده‌اند.

این وارونگی شدید عملکرد وابسته به تقاضا، مشاهده‌ای مهم در آزمایش مقدماتی است، نه مدرکی از اثر همیشگی یکی از کنترلرها. تغییر فاز زیاد در QR و مجموع زمان‌های تخلیه ناشی از آن ممکن است به ازدحام شدید در تقاضای متعادل بالا کمک کند؛ برای بررسی این فرضیه ابزار تشخیصی زمان‌بندی چراغ و صف باقی‌مانده به پروژه اضافه شد. پیش از نتیجه‌گیری نهایی، خروجی‌های این ابزار و حساسیت به شرایط اولیه، افق شبیه‌سازی و پارامترهای کنترلر باید ارزیابی شوند. مقایسه سناریوهای تقاضا در این پژوهش کمک می‌کند بررسی کنیم آیا اثر تغییرپذیری فاصله خروج بر عملکرد نسبی کنترلرها به شدت ترافیک و عدم‌تعادل جهت‌ها وابسته است یا خیر. تمام نرخ‌های طراحی و آستانه‌های کنترلر فرضی باقی می‌مانند و نباید به‌عنوان پارامترهای اعتبارسنجی‌شده میدانی معرفی شوند.

