---
title: Scoring methodology
description: How mastery and knowledge transfer indicators are calculated
---

# Scoring methodology

> These are experimental learning indicators. They have not been validated and are not
> grades or measures of ability.

## Evidence

Each challenge is textbook (`academic`), everyday (`familiar`) or new-situation
(`unfamiliar`).

* A round is one student's work on one challenge. Its first submission is the evidence.
* **Independent** means that first submission was correct with no hint before it.
* Retries do not change the evidence. A new round starts 12 hours after the challenge was
  solved or revealed; the latest round with evidence counts.
* Revealing the answer before submitting produces no evidence.
* A "why" check is offered only if the challenge was solved before the answer was shown.

## Measures (0 to 100)

| Measure            | Definition                                            |
|--------------------|-------------------------------------------------------|
| Academic accuracy  | Independent share of textbook evidence                |
| Practical accuracy | Independent share of everyday and new evidence        |
| Unfamiliar accuracy | Independent share of new-situation evidence          |
| Reasoning quality  | Correct share of answered "why" checks                |
| Knowledge gap      | Academic minus practical                              |

```text
Transfer = 0.50 * practical + 0.30 * unfamiliar + 0.20 * reasoning
```

A transfer score appears only when all three parts exist and there are at least three pieces
of evidence. Otherwise it is empty and the app says what is missing. The overall score is
the mean of the concept scores that exist.

## Limits

* Three items per concept is a very small sample; one answer moves a score a lot.
* Multiple-choice "why" checks can be guessed.
* Unfamiliar questions also count toward practical accuracy, so they weigh twice.
* Mission submissions are self-reported and are not included.
