# Voice AI Hackathon London 2026

**[voiceaihack](https://luma.com/voiceaihack) | 1-day sprint | Ship voice-powered solutions**

This repo provides docs, examples, and ideas for **Track 1 — Voice & Medical**, sponsored by [thymia](https://thymia.ai) and [Speechmatics](https://speechmatics.com).

---

## Your API Access

You've been given two API keys for today:

| Provider            | What it does                                                                                                                                       | Key                    |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------- |
| **Speechmatics**    | Industry-leading speech-to-text with a dedicated **medical domain model** (93% accuracy, 96% medical keyword recall)                               | `SPEECHMATICS_API_KEY` |
| **Thymia Sentinel** | Real-time voice biomarker extraction — reads health signals (stress, fatigue, depression, anxiety) from how someone speaks, not just what they say | `THYMIA_API_KEY`       |

Together these give you **clinical-grade transcription + voice biomarker intelligence** — a uniquely powerful stack for healthcare voice applications.

---

## Quick Start

```bash
# Clone and setup
git clone https://github.com/thymia-ai/voice-ai-hack-lnd-26.git
cd voice-ai-hack-lnd-26

# Install dependencies (requires Python 3.10+)
pip install uv
uv sync

# Set your API keys
cp .env.example .env
# Edit .env with your keys

# Run your first example
uv run examples/00_speechmatics_transcribe/run.py
```

### Prerequisites

- Python 3.10+
- `portaudio` for microphone examples: `brew install portaudio` (macOS) or `sudo apt install portaudio19-dev` (Linux)

---

## Documentation

| Resource                        | Link                                                                                                                      |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Thymia Sentinel Docs            | [thymia-ai.github.io/thymia-sentinel-integrations/1.1.0](https://thymia-ai.github.io/thymia-sentinel-integrations/1.1.0/) |
| Thymia Sentinel GitHub          | [github.com/thymia-ai/thymia-sentinel-integrations](https://github.com/thymia-ai/thymia-sentinel-integrations)            |
| Speechmatics Docs               | [docs.speechmatics.com](https://docs.speechmatics.com)                                                                    |
| Speechmatics Academy (examples) | [github.com/speechmatics/speechmatics-academy](https://github.com/speechmatics/speechmatics-academy)                      |
| Speechmatics Real-Time SDK      | `pip install speechmatics-rt` — [docs](https://docs.speechmatics.com/rt-api-ref)                                          |
| Speechmatics Batch SDK          | `pip install speechmatics-batch` — [docs](https://docs.speechmatics.com/jobsapi)                                          |
| Speechmatics Voice Agent SDK    | `pip install speechmatics-voice` — [docs](https://github.com/speechmatics/speechmatics-python-sdk/tree/main/sdk/voice)    |

---

## Examples

Progressive examples from simple to advanced. Each builds on the previous.

| #   | Example                                                         | What you'll learn                                               |
| --- | --------------------------------------------------------------- | --------------------------------------------------------------- |
| 00  | [Speechmatics Transcribe](examples/00_speechmatics_transcribe/) | Real-time speech-to-text with medical domain model              |
| 01  | [Thymia Sentinel Basics](examples/01_sentinel_basics/)          | Stream audio and get voice biomarker scores                     |
| 02  | [Combined Pipeline](examples/02_combined_pipeline/)             | Speechmatics STT + Thymia Sentinel running together             |
| 03  | [Clinical Voice Monitor](examples/03_clinical_voice_monitor/)   | Real-time patient wellness monitoring with concordance analysis |
| 04  | [Custom Policy](examples/04_custom_policy/)                     | Define your own clinical evaluation logic                       |

---

## The Stack: What Makes This Powerful

### Speechmatics — What They Say

Speechmatics gives you the **words**. Four Python SDKs for different use cases:

| SDK               | Package              | Use case                                             |
| ----------------- | -------------------- | ---------------------------------------------------- |
| **Real-Time STT** | `speechmatics-rt`    | Live transcription from mic/stream                   |
| **Batch STT**     | `speechmatics-batch` | Offline file transcription + sentiment/summaries     |
| **Voice Agent**   | `speechmatics-voice` | Full voice agent with turn detection + speaker focus |

Their **medical domain model** is purpose-built for healthcare:

- **93% accuracy** on clinical audio (7.27% WER)
- **96% medical keyword recall** — drug names, procedures, dosages, clinical shorthand
- **Real-time diarization** — distinguishes clinician vs patient vs family members
- **55+ languages** including bilingual packs for diverse patient populations
- **Sub-second latency** for responsive applications
- **Turn detection** — built-in end-of-utterance detection for natural conversations
- Config: just set `domain="medical"` and `operating_point=OperatingPoint.ENHANCED`

### Thymia Sentinel — How They Say It

Thymia gives you the **voice biomarkers** — clinical signals hidden in how someone speaks:

**Helios** (wellness):

- `distress` `stress` `burnout` `fatigue` `low_self_esteem` — all 0-1 scale

**Apollo** (clinical, PHQ-9 / GAD-7 aligned):

- Depression: `anhedonia` `low_mood` `sleep_issues` `low_energy` `appetite` `worthlessness` `concentration` `psychomotor`
- Anxiety: `nervousness` `uncontrollable_worry` `excessive_worry` `trouble_relaxing` `restlessness` `irritability` `dread`

**Psyche** (real-time affect, ~5s updates):

- `neutral` `happy` `sad` `angry` `fearful` `disgusted` `surprised`

### Concordance Analysis — The Killer Feature

Sentinel detects **mismatches** between what someone says and how they sound:

- Patient says _"I'm fine"_ but voice biomarkers show high distress → **minimization detected**
- This is clinically significant and impossible to catch from text alone

---

## Pre-configured Policies

Your API key comes with these policies ready to use:

| Policy                | What it does                                                                                           |
| --------------------- | ------------------------------------------------------------------------------------------------------ |
| `wellbeing-awareness` | 4 awareness levels (none → aware → supportive → mindful), concordance analysis, suicidal content flags |
| `passthrough`         | Returns raw biomarker values for custom processing                                                     |

You can also define **custom policies** inline — no server-side setup needed. See [Example 04](examples/04_custom_policy/).

---

## Project Ideas for Track 1: Voice & Medical

### Clinical Documentation

**Ambient Clinical Scribe**
Use Speechmatics medical STT to transcribe doctor-patient conversations in real-time. Auto-generate structured clinical notes (SOAP format). Use Thymia biomarkers to flag when the patient shows distress that wasn't captured in their words.

**Medication Review Assistant**
Voice-driven medication reconciliation. Patient reads out their medications, Speechmatics recognizes drug names with high accuracy, and the system cross-references for interactions. Thymia monitors patient confusion or anxiety levels during the process.

### Mental Health & Wellbeing

**Therapy Session Intelligence**
Stream a therapy session through Sentinel to track patient emotional trajectory over time. Detect concordance/minimization patterns. Generate session summaries with biomarker-enriched insights for the therapist to review. Apollo biomarkers are PHQ-9 and GAD-7 aligned — clinically validated instruments.

**Mood Journal with Voice**
Daily voice check-in app. Patient speaks for 1-2 minutes about their day. Speechmatics transcribes, Thymia extracts wellness biomarkers. Track trends over days/weeks. Alert care team if biomarkers indicate declining mental health — even if the patient's words sound positive (concordance analysis).

**Crisis Line Triage**
Real-time monitoring of crisis helpline calls. Sentinel's wellbeing-awareness policy provides 4-level classification + suicidal content flags. Route high-severity calls to senior counsellors. Speechmatics diarization separates caller from counsellor.

### Diagnostics & Screening

**Voice-Based Depression Screening**
Build a conversational agent that conducts a brief structured interview (PHQ-9 style). While the patient responds verbally, Apollo biomarkers score each PHQ-9 dimension from voice alone. Compare self-reported answers with voice-detected indicators for a more objective assessment.

**Cognitive Load Monitor**
Track concentration, restlessness, and fatigue during cognitive assessments or rehabilitation exercises. Use Psyche for real-time affect (is the patient getting frustrated?) and Helios for fatigue/burnout detection. Adapt the assessment difficulty in real-time.

### Telemedicine & Patient Care

**Smart Symptom Checker**
Voice-first symptom triage. Patient describes symptoms verbally (Speechmatics with medical domain for accurate symptom recognition). Thymia biomarkers add a pain/distress signal layer — a patient describing chest pain while showing high voice distress might be prioritized differently than one who sounds calm.

**Post-Op Follow-Up Bot**
Automated voice check-in calls to post-surgical patients. Speechmatics transcribes their responses to recovery questions. Thymia monitors for signs of depression, fatigue, or distress that are common post-surgery but often unreported. Flag concerning patients for nurse follow-up.

**Multilingual Patient Intake**
Voice-driven patient intake that works across languages (Speechmatics supports 55+). Capture medical history, current medications, allergies. Thymia biomarkers work language-independently on the audio signal — detect patient anxiety or confusion regardless of what language they speak.

### Accessibility

**Voice-Controlled Medical Record Navigation**
Hands-free EHR navigation for clinicians. Voice commands to search patient records, dictate notes, order tests. Speechmatics medical model ensures accurate recognition of clinical terminology. Could integrate with FHIR APIs.

**Accessible Health Information**
Voice interface for patients with limited literacy or visual impairments. Ask health questions verbally, get spoken responses. Thymia monitors comprehension indicators (confusion, frustration) and adjusts explanation complexity.

---

## Architecture Patterns

### Pattern 1: Transcription + Biomarkers (Most Common)

```
Microphone → Speechmatics (STT) → Transcript
     ↓
Thymia Sentinel (biomarkers) → Policy Results
     ↓
Your App (combines transcript + biomarkers)
```

Sentinel runs as a **sidecar** — it receives a copy of the audio alongside your STT pipeline. This means:

- LLM/STT updates don't break biomarker functionality
- Clear separation of concerns
- You get both text AND voice intelligence

### Pattern 2: Voice Agent with Health Monitoring

```
Speechmatics Flow (ASR + LLM + TTS) → Conversation
          ↓ (audio fork)
Thymia Sentinel → Real-time biomarker alerts
          ↓
Agent adjusts behavior based on patient state
```

### Pattern 3: Batch Analysis

```
Recorded Audio → Speechmatics Batch (with sentiment + summarization)
      ↓
      → Thymia REST API (biomarker scores)
      ↓
Combined Report (transcript + sentiment + biomarkers)
```

---

## Judging Criteria

| Criterion               | Weight | What judges look for                                      |
| ----------------------- | ------ | --------------------------------------------------------- |
| Innovation & Creativity | 25%    | Novel approach, original thinking                         |
| Technical Execution     | 25%    | Code quality, architecture, completeness                  |
| Voice AI Integration    | 25%    | Depth of voice tech usage (STT, biomarkers, voice agents) |
| Impact & Practicality   | 15%    | Real-world applicability, addresses genuine need          |
| Presentation & Demo     | 10%    | Clear demo, compelling story                              |

**Tip**: Projects that leverage _both_ Speechmatics and Thymia Sentinel will score higher on Voice AI Integration — you're combining what people say with how they say it.

---

## Useful Links

- [Speechmatics Portal](https://portal.speechmatics.com) — manage API keys, monitor usage
- [Speechmatics Medical Domain](https://www.speechmatics.com/company/articles-and-news/the-next-generation-of-ai-medical-speech-recognition-is-here) — deep dive on medical model
- [Thymia Sentinel GitHub](https://github.com/thymia-ai/thymia-sentinel-integrations) — source code and additional examples
- [Hackathon Event Page](https://luma.com/voiceaihack)
- [voiceaispace.com](https://voiceaispace.com)

---

## Support

Stuck? Find the **Thymia** and **Speechmatics** team members at the event — we're here to help you ship.

For Thymia Sentinel issues: `support@thymia.ai`
