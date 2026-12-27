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
* **Independent** requires a correct first submission without prior hints. In Studio a
  guess or an unverified attempted method can mark that round as assisted. A provider
  outage on its own does not count against the learner.
* Retries do not change the evidence. A new round starts 12 hours after the challenge was
  solved or revealed; the latest round with evidence counts.
* Revealing the answer before submitting produces no evidence.
* A "why" check is offered only if the challenge was solved before the answer was shown.
* Generated challenges count once per setting identifier in each 12 hour window, so making
  many similar questions does not add evidence.

## Measures (0 to 100)

| Measure            | Definition                                            |
|--------------------|-------------------------------------------------------|
| Academic accuracy  | Independent share of textbook evidence                |
| Practical accuracy | Independent share of everyday and new evidence        |
| Unfamiliar accuracy | Independent share of new-situation evidence          |
| Reasoning quality  | Mean of "why" checks (100 or 0) and explanation scores |
| Knowledge gap      | Academic minus practical                              |

An explanation score comes from Sarvam 105B and is clamped to its status: verified 70 to
100, partly correct 40 to 69, misconception 0 to 39. Guesses, unclear text and unavailable
AI give no score. Only the first scored explanation of a solved round counts, and never
after the answer was revealed.

```text
Transfer = 0.50 * practical + 0.30 * unfamiliar + 0.20 * reasoning
```

A transfer score appears only when all three parts exist and there are at least three pieces
of evidence. When generated work contributes, two distinct settings also need
independently verified methods, including at least one unfamiliar setting. A previously
attempted generated setting is no longer novel. Otherwise the score is empty and the app says what is missing. The overall score is
the mean of the concept scores that exist.

## Limits

* Three items per concept is a very small sample; one answer moves a score a lot.
* Multiple-choice "why" checks can be guessed.
* Explanation scores from a language model are not validated against teacher judgement.
* Unfamiliar questions also count toward practical accuracy, so they weigh twice.
* Mission submissions are self-reported and are not included.
