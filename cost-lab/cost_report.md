## December cost report

The prices are made up for training. Before the change, each task cost **INR 4.00** in model charges and **INR 7.75** including fixes for wrong answers, using all-large routing, no cache, and 5,000 document tokens. The current settings use topic routing, caching, and 800 document tokens. Each task now costs **INR 0.89** in model charges and **INR 4.64** including fixes. Quality did not change: both settings produced **37 of 40 right answers**.

At 10,000 tasks per month, the model cost would fall from **INR 40,000** to **INR 8,880**, saving **INR 31,120** a month.

The returns team was a real problem. It spent **INR 5,686** against a **INR 1,500** budget, and the forecast is **INR 10,368**. On December 16 it spent **INR 4,962.18** against a normal day of **INR 45**. The cause was one repeated task, **RET-16-014**, called **641 times**: 640 calls used the large model and cost **INR 4,920.41**.

### Rules for next month

1. Keep topic routing, caching, and the 800-document-token limit.
2. Deduplicate task IDs and pause repeated processing instead of allowing the same task to run again automatically.
3. Alert the returns team before its monthly forecast crosses the **INR 1,500** budget.
