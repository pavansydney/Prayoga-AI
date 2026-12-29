---
title: PRAYOGA 90-second demo script and submission kit
description: Recording plan, social posts and product feedback draft for the Sarvam Year-End Hackathon
---

## Before recording

* Record on the live site with a phone-sized window, using a fresh browser profile
* Capture system audio so the Bulbul voice is heard
* Rehearse once; every challenge is generated live, so numbers and stories vary
* Use a nickname only and no personal details on screen

## 90-second script

| Time    | On screen                                                         | Say                                                                                       |
|---------|-------------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| 0-8 s   | First screen                                                      | "A student can score full marks in maths and still not understand a discount in a shop."  |
| 8-18 s  | Switch to తెలుగు, tap Cricket                                      | "PRAYOGA starts with what the child loves, in their language. No sign-up."                |
| 18-30 s | Challenge appears, play the question                              | "Sarvam 105B invents it and solves it twice; our server checks the numbers."              |
| 30-42 s | Answer correctly, then type or say "I just guessed it"            | "The answer is right. But is it understanding?"                                           |
| 42-55 s | Tutor asks which operation and why                                | "PRAYOGA does not accept a guess. It asks for the method."                                |
| 55-65 s | Speak the method in Telugu, method verified                       | "Saaras hears the explanation in the mother tongue."                                      |
| 65-80 s | Tap the next challenge, solve and explain the new setting         | "Now the same idea in a completely different part of life."                               |
| 80-90 s | **My skills** checklist                                           | "Evidence of what the child can do. The world is the classroom."                          |

If a generation fails during recording, press **Try again**; do not splice in a different result.

## Social posts

Tag `@SarvamAI` and `@SarvamForDevs`, add `#SarvamYearEndHackathon`, then submit each link on the
[hackathon page](https://www.sarvam.ai/year-end-hackathon). Up to five posts a day count.

1. "A correct answer can be a guess. PRAYOGA asks Class 5-10 students to explain it in Telugu, Hindi or
   English, then use the idea somewhere new. Built with Sarvam 105B, Saaras and Bulbul.
   <https://prayoga-ai-dev-5cfc.centralindia.cloudapp.azure.com/> @SarvamAI @SarvamForDevs
   #SarvamYearEndHackathon"
2. "Lesson from building: don't let a language model mark its own maths. Our server checks every question
   with exact arithmetic and blocks impossible cases like winning 7 of 5 matches. @SarvamAI @SarvamForDevs
   #SarvamYearEndHackathon"
3. Post the demo video with: "Learn it. Explain it. Apply it. PRAYOGA in 90 seconds. @SarvamAI
   @SarvamForDevs #SarvamYearEndHackathon"

## Product feedback draft

Submit through the [feedback form](https://tally.so/r/EqK2bo) (+10 points). These were seen while
building and testing PRAYOGA:

* Three-language structured JSON from `sarvam-105b` sometimes ends with `finish_reason=length`, even with
  a few thousand output tokens. Token guidance for Indic scripts would help.
* In multilingual JSON, English fields occasionally come back in another script.
* Translated word problems sometimes drop or repeat a number, so every number is checked after translation.
* Percentage problems sometimes come with expressions that use `0.2` instead of the stated `20`.

## Submission checklist

* [ ] Watch the Sarvam Discord for the final submission form (closes 12 AM IST, 30 December)
* [ ] Public GitHub repository updated with today's commit
* [ ] Live link, demo video and README in the form
* [ ] Track: Learn a New Skill; team members listed
* [ ] Leaderboard update sent with every Sarvam product used (reviews pause 12 AM to 8 AM IST)
