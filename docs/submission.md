# PRAYOGA AI | Learn a New Skill

**Team Dvaya Labs** · [Azure pilot](https://prayoga-ai-dev-5cfc.centralindia.cloudapp.azure.com/) · [Repository](https://github.com/pavansydney/Prayoga-AI)

## What to show

Use the live pilot for the skill passport. Tap a topic on the first screen, then follow the [demo script](demo-script.md). After the first teach-back, open **More ways to learn** for **Plan my next steps**. A correct guess followed by a repair stays assisted.
Browser calls can receive skill, question, setting, method status, independent-setting
count and the last detected misconception as agent variables. The hosted agent must
use those variables in its instructions. The app does not grade the call. Confirm
the deployed agent responds to the lesson before demonstrating contextual voice.


A correct answer can come from a guess. PRAYOGA asks learners to explain how they got there and tests whether the same idea makes sense in a new setting. Learners can use English, Telugu or Hindi. Numerical correctness comes from server-side arithmetic. Language and reasoning judgments can still be wrong.

### Judge walkthrough on the current source

1. Create a fresh profile using a nickname. In Ask PRAYOGA, expand **Listen to how it works**. Switch languages to hear the guide. Return to the language you want to practise in.
2. Ask for density through pottery, or choose another measurable skill. Use the generated numbers. If generation cannot be verified, retry. There is no substitute question bank in Studio.
3. Solve the challenge. On the explanation step, try **Help me think it through**. Prism decides whether to focus on units or the relationship between quantities. Gemma 4 asks a guiding question. Using help before the first judged explanation marks the attempt assisted.
4. Dictate your reasoning, review the text and numbers, then send it. A guess can be corrected. After verification, change an input in the experiment when available. The slider doesn't award points.
5. Ask for a three-day practice plan if configured. Then pick a different setting and explain the same idea without help. Check Growth for independent evidence. One success does not demonstrate mastery.

## Release configuration

Follow the [README](../README.md) for the local app. The Azure pilot runs the current build. Record the walkthrough from it and follow the [demo script](demo-script.md). The checked-in audio guides need no extra provisioning.

- **Prism and Token Factory** use the existing server-side SARVAM_API_KEY. Each optional coaching request consumes two LLM reservations. [Code](../backend/app/services/ai/coaching.py) · [Decisions API](https://docs.sarvam.ai/api/token-factory/decisions-api) · [Token Factory](https://docs.sarvam.ai/api/token-factory).
- **Dictate** uses the learner's short WAV only when they ask to speak a method. It shares the speech input quota. Saaras still handles learning requests and numeric answers. The text is editable before evaluation. PRAYOGA does not save the recording. [Code](../backend/app/services/ai/stt.py) · [Dictate](https://docs.sarvam.ai/api/api-guides-tutorials/dictate/overview).
- **Content Studio** runs at release time. The English clip came from Bulbul. [build_guide.py](../backend/build_guide.py) submitted the synthetic guide for Telugu and Hindi dubbing with a preset voice and cloning disabled. It downloads completed audio exports. Run only to rebuild the guides because this spends credits. Use --resume with the previous job ID to avoid repeat charges. [Dubbing API](https://docs.sarvam.ai/creative/api/dubbing/overview).
- **Managed Agents** uses a published agent in the same Sarvam account as the key. Set SARVAM_PLANNER_ID on the backend only. The owner has a local ID in the excluded backend/.env. Other builders can follow the [Managed Agents quickstart](https://docs.sarvam.ai/managed-agents/quickstart) to publish their own agent. Instruct it to return three short daily activities in the requested language, ending with a teach-back. Use no connectors or external tools. Leave the setting blank to hide the planner. Each plan creates a hosted conversation and a turn, charged against two LLM reservations. Only the skill identifier, language and aggregate independent/assisted setting counts are supplied as learner context. Provider-side retention may apply. Do not claim separate Cowork points unless Sarvam confirms eligibility.
- **Voice Agents** requires a separate [workspace](https://apps.sarvam.ai/) and [workspace key](https://docs.sarvam.ai/api-reference/deployments/list). For browser calls set SARVAM_VOICE_ORG_ID, SARVAM_VOICE_WORKSPACE_ID, SARVAM_VOICE_APP_ID and SARVAM_VOICE_API_KEY in backend/.env and restart. Home → Talk to PRAYOGA → Start voice practice requires microphone permission. The authenticated POST /api/v1/voice/session signs a call for the configured tutor. The adapted [browser SDK](../frontend/vendor/sarvam/prepare.mjs) sends audio directly to Sarvam with a random session identifier. Sarvam may retain audio or transcripts. PRAYOGA displays turns in memory and does not grade them. The browser ends practice after 90 seconds. AI_DAILY_VOICE_SESSION_LIMIT defaults to 12 signings. Neither control guarantees a billing ceiling. Session signing verified, live audio pending.
- The optional [teacher workstation tool](../backend/voice_practice.py) is separate from browser speech. Set SARVAM_VOICE_ORG_ID, SARVAM_VOICE_WORKSPACE_ID and SARVAM_VOICE_API_KEY privately and run python voice_practice.py from backend to list the deployment count without opening the microphone. To try an oral session, configure a deployed agent with a skill variable and a teach-back prompt, set SARVAM_VOICE_APP_ID, install PortAudio and sarvam-conv-ai-sdk[all]==1.1.1 in an isolated workstation environment and run python voice_practice.py --skill "unit rates". A local confirmation is required before audio transmission. This optional session uses a separate provider account quota. [Python SDK](https://docs.sarvam.ai/voice-agents/deploy/sdks/python). Live session unverified. Exclude this from demonstrated products until verified.

## Final checks

Check anonymous HTTPS access, create a new profile, test the mic and language switch on a phone, and verify that the current API exposes the new routes. Review usage and remaining credits before opening the pilot to a large audience. Record a fresh walkthrough of the actual deployed build. Keep the existing demo labelled as a prior release. Never submit credentials, raw receipts or private learner examples.
