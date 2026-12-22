# Stage 16 · Paired comparison

## Objective

Measure how discharge variability and demand affect queue time, the QR advantage and the chance of worse performance over one hour. The Stage 15 QR policy remains the primary comparison.

## Inputs and sources

[Stage 15](15_high_asymmetric_comparison.md) supplies the controller rules. The [project design](../README.md) supplies the rates and headways. All arrivals are synthetic. Moderate, High and Asymmetric use 350/350, 700/700 and 650/250 vehicles per hour. Peak uses 350, 700 and 350 per road in three equal 20-minute blocks. Equal blocks are a new design choice. A fixed Webster plan uses the known hourly mean of 466.67 per road, giving a 50-second cycle and 19 seconds of green per road. No future arrivals are observed.

## How it works

1. Start empty with A green. Simulate 3,600 seconds without warm-up. Carry queues and signal state through the peak boundaries.
2. Use 100 fresh replications per condition, a practical precision budget giving about ±10 percentage points at worst for a 95% risk interval. The seed starts at 1,000,000 and advances by 100 per run. Reuse matched streams across policies and CVs. Different policies may consume different numbers of headways.
3. Hold mean headway at 2 seconds. Use constant headways at CV 0 and lognormal headways at 0.15, 0.30 and 0.50. Keep the shared inclusive green-end rule.
4. Compare Webster with original QR. For the exploratory Check only, set the difference threshold above the total vehicle count so it cannot trigger. All other settings remain fixed. This check was chosen after seeing the pilot.

## Outputs

[Summary](../stage16/summary.csv) gives mean total waiting in vehicle-seconds, mean combined queue (TTS divided by 3,600), departures, remaining vehicles and mean delay among completed vehicles. This last measure excludes unfinished vehicles and can understate congestion. Delta is QR or Check minus Webster. Each 95% interval uses paired differences (mean ± 1.96 standard errors) or Wilson limits for the risk of strictly positive differences. Intervals are pointwise. They do not test differences between CV levels.

## Verification

All 109 earlier tests and six new tests passed. Every run checks vehicle counts. A separate test reconstructs TTS from each vehicle's arrival and exit or the end of the hour. To rerun, see the [commands](../stage16/README.md).

## Findings

| Demand | CV | Webster TTS | QR TTS | Check TTS | QR worse |
|---|---:|---:|---:|---:|---:|
| Moderate | 0.0 | 9,324 | 7,767 | 7,565 | 0% |
| Moderate | 0.15 | 9,797 | 8,006 | 7,606 | 0% |
| Moderate | 0.3 | 9,902 | 8,096 | 7,654 | 0% |
| Moderate | 0.5 | 10,262 | 8,186 | 7,723 | 0% |
| High | 0.0 | 52,068 | 351,739 | 31,112 | 100% |
| High | 0.15 | 54,411 | 464,526 | 32,637 | 100% |
| High | 0.3 | 55,273 | 457,437 | 33,100 | 100% |
| High | 0.5 | 57,504 | 429,235 | 33,903 | 100% |
| Asymmetric | 0.0 | 13,692 | 11,523 | 10,862 | 0% |
| Asymmetric | 0.15 | 14,132 | 11,969 | 10,950 | 2% |
| Asymmetric | 0.3 | 14,505 | 12,022 | 11,014 | 1% |
| Asymmetric | 0.5 | 14,964 | 12,206 | 11,125 | 0% |
| Peak | 0.0 | 48,811 | 65,875 | 14,984 | 95% |
| Peak | 0.15 | 49,534 | 94,761 | 15,527 | 100% |
| Peak | 0.3 | 49,369 | 91,829 | 15,722 | 100% |
| Peak | 0.5 | 49,086 | 84,944 | 16,259 | 100% |

### Interpretation

**RQ1.** Mean waiting rose from CV 0 to 0.50 for both primary controllers in every scenario. The response was nonlinear. Under High demand, QR waiting peaked at CV 0.15 with 255.27 vehicles left on average. At CV 0.50 the mean residual was 234.72.

**RQ2.** Original QR reduced mean waiting in Moderate and Asymmetric demand but increased it in High and Peak at every CV. In Peak at CV 0.15, only 2.17 vehicles remained on average, yet QR accumulated 94,761 vehicle-seconds against 49,534 for Webster. Recovery can hide earlier congestion in the final queue count.

**RQ3.** QR was worse in 0 of 100 Moderate runs and 100 of 100 High runs at each CV. Corresponding 95% Wilson intervals are 0–3.7% and 96.3–100%. Peak risk rose from 95% to 100% in the samples. The observed extremes do not establish certainty.

**Sensitivity.** Removing the queue-difference trigger reduced average TTS in every cell. This supports a contribution from the trigger within this model. The check is exploratory. Conclusions are specific to synthetic demand, the selected timing plans and a one-hour horizon. Field performance remains untested.

---
# مرحلهٔ ۱۶ · مقایسهٔ جفت‌شده

## هدف

بررسی اثر تغییرپذیری فاصلهٔ زمانی خروج و تقاضا بر زمان انتظار، مزیت کنترل صف‌محور و احتمال عملکرد ضعیف‌تر در یک ساعت. کنترل صف‌محور مرحلهٔ ۱۵ همچنان مبنای مقایسهٔ اصلی است.

## ورودی‌ها و منابع

قواعد کنترل از [مرحلهٔ ۱۵](15_high_asymmetric_comparison.md) و نرخ‌ها و فاصله‌های خروج از [طرح پروژه](../README.md) گرفته شده‌اند. همهٔ ورودی‌ها شبیه‌سازی شده‌اند. نرخ‌های دو مسیر در تقاضای متوسط، سنگین و نامتقارن به‌ترتیب ۳۵۰ و ۳۵۰، ۷۰۰ و ۷۰۰، و ۶۵۰ و ۲۵۰ خودرو در ساعت هستند. در سناریوی اوج، نرخ هر مسیر در سه بازهٔ مساوی ۲۰ دقیقه‌ای به‌ترتیب ۳۵۰، ۷۰۰ و ۳۵۰ است. انتخاب بازه‌های مساوی فرض جدید است. برنامهٔ ثابت وبستر با میانگین از پیش معلوم ۴۶۶٫۶۷ برای هر مسیر، چرخهٔ ۵۰ ثانیه‌ای و سبز ۱۹ ثانیه‌ای برای هر مسیر دارد. از ورودهای واقعی آینده استفاده نمی‌شود.

## روش اجرا

۱. شبیه‌سازی با صف‌های خالی و سبز مسیر اول شروع می‌شود و ۳۶۰۰ ثانیه بدون دورهٔ گرم‌سازی ادامه دارد. در مرز بازه‌ها صف‌ها و وضعیت چراغ حفظ می‌شوند.

۲. برای هر حالت ۱۰۰ تکرار تازه در نظر گرفته شد که در بدترین حالت دقتی حدود مثبت و منفی ۱۰ واحد درصد برای بازهٔ ۹۵ درصدی احتمال می‌دهد. بذر اولیه ۱٬۰۰۰٬۰۰۰ است و هر بار ۱۰۰ واحد زیاد می‌شود. جریان‌های تصادفی در کنترل‌کننده‌ها و سطوح ضریب تغییرات متناظرند. تعداد فاصله‌های خروج مصرف‌شده ممکن است بین کنترل‌کننده‌ها متفاوت باشد.

۳. میانگین فاصلهٔ خروج ۲ ثانیه است. در ضریب تغییرات صفر، فاصله ثابت و در سطوح ۰٫۱۵، ۰٫۳۰ و ۰٫۵۰ دارای توزیع لگ‌نرمال است. قاعدهٔ مشترک مجاز بودن خروج دقیقاً در پایان سبز حفظ می‌شود.

۴. وبستر با کنترل صف‌محور اصلی مقایسه می‌شود. فقط در آزمون حساسیت اکتشافی، آستانهٔ اختلاف صف از کل تعداد ورودی‌ها بزرگ‌تر است تا هرگز فعال نشود. همهٔ تنظیمات دیگر ثابت می‌مانند. این آزمون پس از مشاهدهٔ نتایج مقدماتی انتخاب شد.

## خروجی‌ها

[جدول خلاصه](../stage16/summary.csv) میانگین کل انتظار برحسب خودرو‌ثانیه، میانگین مجموع طول صف‌ها (کل انتظار تقسیم بر ۳۶۰۰)، تعداد خروجی‌ها، تعداد باقی‌مانده‌ها و میانگین تأخیر خودروهای خارج‌شده را نشان می‌دهد. معیار آخر خودروهای باقی‌مانده را حذف می‌کند و ممکن است ازدحام را کمتر نشان دهد. اختلاف برابر است با نتیجهٔ کنترل اصلی یا آزمون حساسیت منهای وبستر. بازه‌های ۹۵ درصدی با اختلاف‌های جفتی (میانگین به‌علاوه و منهای ۱٫۹۶ خطای استاندارد) یا روش ویلسون برای احتمال اختلاف اکیداً مثبت محاسبه می‌شوند. هر بازه مختص همان حالت است و تفاوت بین سطوح ضریب تغییرات را آزمون نمی‌کند.

## راستی‌آزمایی

تمام ۱۰۹ تست قبلی و شش تست جدید موفق بودند. تعداد خودروها در هر اجرا کنترل می‌شود. یک تست جداگانه کل انتظار را از زمان ورود هر خودرو تا خروج یا پایان ساعت بازسازی می‌کند. برای اجرای مجدد [دستورها](../stage16/README.md) را ببینید.


## یافته‌ها

| تقاضا | ضریب تغییرات | کل انتظار وبستر | کل انتظار صف‌محور اصلی | کل انتظار آزمون حساسیت | درصد عملکرد ضعیف‌تر کنترل اصلی |
|---|---:|---:|---:|---:|---:|
| متوسط | 0.0 | 9,324 | 7,767 | 7,565 | 0% |
| متوسط | 0.15 | 9,797 | 8,006 | 7,606 | 0% |
| متوسط | 0.3 | 9,902 | 8,096 | 7,654 | 0% |
| متوسط | 0.5 | 10,262 | 8,186 | 7,723 | 0% |
| سنگین | 0.0 | 52,068 | 351,739 | 31,112 | 100% |
| سنگین | 0.15 | 54,411 | 464,526 | 32,637 | 100% |
| سنگین | 0.3 | 55,273 | 457,437 | 33,100 | 100% |
| سنگین | 0.5 | 57,504 | 429,235 | 33,903 | 100% |
| نامتقارن | 0.0 | 13,692 | 11,523 | 10,862 | 0% |
| نامتقارن | 0.15 | 14,132 | 11,969 | 10,950 | 2% |
| نامتقارن | 0.3 | 14,505 | 12,022 | 11,014 | 1% |
| نامتقارن | 0.5 | 14,964 | 12,206 | 11,125 | 0% |
| اوج | 0.0 | 48,811 | 65,875 | 14,984 | 95% |
| اوج | 0.15 | 49,534 | 94,761 | 15,527 | 100% |
| اوج | 0.3 | 49,369 | 91,829 | 15,722 | 100% |
| اوج | 0.5 | 49,086 | 84,944 | 16,259 | 100% |

### تفسیر

**پرسش اول.** میانگین انتظار در تمام سناریوها برای هر دو کنترل‌کنندهٔ اصلی از ضریب تغییرات صفر تا ۰٫۵۰ افزایش یافت. پاسخ غیرخطی بود. در تقاضای سنگین، انتظار کنترل صف‌محور در ضریب ۰٫۱۵ به اوج رسید و میانگین تعداد خودروهای باقی‌مانده ۲۵۵٫۲۷ بود. در ضریب ۰٫۵۰ این میانگین ۲۳۴٫۷۲ بود.

**پرسش دوم.** کنترل صف‌محور اصلی در همهٔ سطوح ضریب تغییرات، میانگین انتظار را در تقاضای متوسط و نامتقارن کاهش و در تقاضای سنگین و اوج افزایش داد. در سناریوی اوج با ضریب ۰٫۱۵، به‌طور میانگین فقط ۲٫۱۷ خودرو باقی ماند، اما انتظار کل کنترل صف‌محور ۹۴٬۷۶۱ خودرو‌ثانیه و وبستر ۴۹٬۵۳۴ بود. کاهش صف در دورهٔ بازیابی می‌تواند ازدحام قبلی را در شمارش پایان ساعت پنهان کند.

**پرسش سوم.** در هر سطح ضریب تغییرات، کنترل صف‌محور در صفر مورد از ۱۰۰ اجرای متوسط و ۱۰۰ مورد از ۱۰۰ اجرای سنگین ضعیف‌تر بود. بازه‌های ۹۵ درصدی ویلسون به‌ترتیب صفر تا ۳٫۷ درصد و ۹۶٫۳ تا ۱۰۰ درصد هستند. در نمونه‌های سناریوی اوج، احتمال مشاهده‌شده از ۹۵ به ۱۰۰ درصد رسید. این مقادیر حدی به معنای قطعیت نیستند.

**حساسیت.** حذف شرط اختلاف صف در تمام حالت‌ها میانگین کل انتظار را کاهش داد. این یافته نقش شرط اختلاف صف را در همین مدل تأیید می‌کند. آزمون اکتشافی است. نتیجه‌گیری به تقاضای شبیه‌سازی‌شده، برنامه‌های زمانی انتخاب‌شده و افق یک‌ساعته محدود است. عملکرد میدانی هنوز بررسی نشده است.
