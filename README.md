# Partner Call Town

> **Which hotels should you ring this week?** A planned list of 100 calls reaches 859 later complaints. Ringing the worst-rated with one script reaches 175.

**Which hotel partners should an account team ring this week, and what should each call be about?** This project answers that with 203,787 real guest reviews published by Booking.com, and hands the caller a list, a script and a follow-up tracker.

**[Play the ten-call evening](https://harshpaswanpro.github.io/partner-call-town/)** (works on a phone too)

![Tour of the 3D hill town](assets/tour.gif)

## The short version

- The data covers 5,000 properties in 120 countries during 2023. I sorted what guests disliked into 17 topics. Eleven are things a partner can change after a phone call, such as check-in messages, cleaning checks or parking details.
- The plan sees only January to August. I then check it against what guests wrote from September to December.
- **With 100 calls, the planned order reaches 859 later complaints. Ringing the lowest-scored partners with one standard script reaches 175.**
- **Most of the gain comes from the topic, not the order.** Giving each partner its own topic adds 244 complaints over one script. The better order adds 103 more.
- "Reached" means the call was about the topic guests later complained about. It does not prove the call would have prevented the complaint.

![Later complaints reached by four ways of choosing calls](assets/calls.png)

| Calls | Planned order, own topic | Most reviews, own topic | Most reviews, same script | Lowest score, same script |
|---:|---:|---:|---:|---:|
| 50 | 608 | 503 | 305 | 91 |
| 100 | **859** | 756 | 512 | 175 |
| 250 | 1,426 | 1,288 | 988 | 383 |
| 500 | 2,045 | 1,897 | 1,540 | 791 |

## Three places to visit

| Place | What you do there |
|---|---|
| **Town** | You have ten calls. Pick a house, choose a topic, choose what to say, and see how many later complaints you reached. |
| **Towers** | Change the number of calls and watch four ways of choosing race each other. |
| **Lanterns** | See all 17 topics, sorted by what it takes to fix them: better words, a new routine or building work. |

## Made for the caller

| File | What it holds |
|---|---|
| [playbook/CALL_PLAYBOOK.md](playbook/CALL_PLAYBOOK.md) | How to open the call, one question and one action for each topic, and how to handle a "no" |
| [playbook/PARTNER_TRAINING.md](playbook/PARTNER_TRAINING.md) | A short session that teaches partners to find and fix their own top topic |
| [playbook/MEASURING.md](playbook/MEASURING.md) | How to test whether the calls really work |
| [playbook/call_tracker.xlsx](playbook/call_tracker.xlsx) | The first 100 calls, with status, follow-up dates and a live summary |

## Run it

```
pip install -e ".[dev]"
calldesk report                       # rebuild the results, chart, page and tracker
calldesk order                        # compare the four ways of choosing
calldesk calls reviews.csv --country India --calls 40 --caller Asha --out calls.xlsx
calldesk prepare val.csv              # recount from the official review file
pytest -q
```

`calldesk calls` works on any review file with the same column names as Booking.com's.

## How the order is worked out

1. A keyword rule marks which topics each review mentions. The counting is SQL, in [src/calldesk/sql](src/calldesk/sql).
2. A property with 2 complaints in 10 reviews is not treated as surely worse than one with 15 in 100. Small counts are pulled towards the average, and the strength of that pull is learned from January to August.
3. The expected complaint rate is multiplied by the property's review count, so busy places with a clear problem come first.
4. Each property is called about its highest topic.

I redrew the properties 1,000 times to see how much luck matters. At 100 calls, the planned order leads the next best way by 26 to 190 complaints in 95% of the draws.

## What this cannot tell you

- Nobody was called. Only a test with partners who are left alone can show that calls reduce complaints. The plan for one is in [MEASURING.md](playbook/MEASURING.md).
- Only the 2,786 properties with enough reviews in both periods could be checked. They received 10,314 later complaints on call topics.
- If every one of them got a call, their own topics would cover 3,724 of those complaints.
- The keyword rules make mistakes. I checked 110 tagged comments with AI help and 101 were right. In 50 untagged comments, 9 mentioned a topic that the rules missed.
- The reviews are in English only, and the file does not say how many guests stayed without writing.

## Data

[Booking.com accommodation reviews](https://huggingface.co/datasets/Booking-com/accommodation-reviews), described in [bookingcom/ml-dataset-reviews](https://github.com/bookingcom/ml-dataset-reviews). The licence allows non-commercial use only. This repository holds counts, not review text, and the property numbers are my own.

This is an independent student project, built with AI assistance. It is not connected with Booking.com.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
