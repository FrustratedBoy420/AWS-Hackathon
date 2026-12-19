# Miraaz | Services, models and implementation
19 December 2026 • AWS Winter Hacks • Engineering decisions for Shreyash and Mridul

## The build I would ship

Use one local application, one speech recogniser and one shared instruction-following model. Run the scheduling, graph commits and replay in code. Run AWS Strands Agents on the demo laptop. Keep a switch for managed inference if the laptop is slow and the account allows it. Do not train a model this weekend.

> Test one real correction first. Say “Do chamach ghee … nahi, dhai.” Show a single 2.5-spoon entry, the superseded two-spoon claim and the original audio. The recording must still be running.

### Choose by the constraint you actually have

| Situation | Speech and reasoning | Cost and decision |
|---|---|---|
| Existing laptop, no cloud spend | Multilingual faster-whisper small, CPU INT8. AWS Strands Agents with a local Ollama Qwen3 4B model. | $0 metered APIs after downloads. Hardware, electricity and time still matter. Benchmark first. |
| Local speech works but the LLM lags | Keep speech local. Send small text excerpts through Strands to Bedrock Qwen3 Next in Mumbai if permitted. | About $0.013 in model tokens for the example session on page 6. No paid audio stream. |
| Local speech misses Hindi corrections | Compare Amazon Transcribe Streaming with the same recorded phrases. Keep the better recogniser. | Metered audio if eligible allowances or credits do not cover it. Verify the account before enabling. |
| No model responds in time | Keep recording and storing evidence. Mark the interpretation as pending. Replay from the last final event when available. | This protects the session. A replay-only build does not prove live inference. |

### What counts for AWS

The organiser explicitly lists Strands Agents as an AWS open-source option, allows local execution without an AWS account and judges both approaches equally. Show Strands actually turning a final utterance and retrieved context into a graph proposal. Trace the event, validation and result in the recording. A logo or an unused dependency is insufficient. The organiser lists midnight IST on Sunday 20 December as the close. Aim for 21:00 IST to allow time for upload and review. (audit L2) Read "midnight" as 23:59 IST on 20 December, not 00:00; confirm on the rules page.

> DECISION NEEDED (owner): Quote the exact rubric line that "allows local execution without an AWS account and judges both approaches equally", or keep one real AWS API call in the demo as insurance? (audit H2)

This plan extends the original Miraaz-Agent-Handoff.md. For runtime choices, use this plan in place of section 8’s suggested cloud defaults. It avoids depending on Transcribe or cross-region Bedrock access. The team still needs to test its account, models and microphone on the demo device.

> DECISION NEEDED (owner): Which single AWS proof does step 1 target: Amazon Transcribe Streaming (handoff section 10 and 13) or local speech plus a Strands trace (this plan)? (audit H1)

Sources: [Official brief and rubric](https://www.wemakedevs.org/aws/winter) · [Rules](https://www.wemakedevs.org/aws/winter/rules) · [AWS Strands release](https://aws.amazon.com/blogs/opensource/introducing-strands-agents-an-open-source-ai-agents-sdk/)

## Turning the whiteboard into code

Keep the three persistent worker roles and the temporary researcher. Only two model families are necessary. The main engineering correction is separating inference from authority over shared state.

| Whiteboard component | Implementation | Why it belongs here |
|---|---|---|
| Microphone and Worker 1 | Browser AudioWorklet, bounded audio spool and a multilingual speech recogniser | Capture stays independent of the speed of every downstream job. |
| Append-only event stream | SQLite in WAL mode on local disk. One writer. Store clip references separately. | Deduplicate by session, source segment and revision. Retain corrections. |
| Central orchestrator | One asyncio event loop with separate queues for observations and completed proposals. | Typed dispatch and fair scheduling are easier to audit than a learned scheduler. |
| Context researcher and recipe knowledge | Temporary retrieval job, curated recipe passages, SQLite FTS5 and a cached comparison | Retrieval supplies plausible paths. It cannot prove what Dadi did. |
| Worker 2, expansion | One Strands model call on a meaningful turn. Validate a typed proposal. | Extract actions and candidate changes. Never let the model write to the graph. |
| Worker 3, pruning | Deterministic evidence and dependency rules. Reuse the same model only for ambiguous references. | Shared weights are enough. A correction should not automatically trigger a second inference. |
| Graph change | Event-specific join, version validation and bounded wait policy | Forward independent work immediately. Coordinate only conflicting updates. |
| Versioned kitchen | Append-only evidence, atomic compare-and-swap revision, snapshots and replay | Version control needs durable history and conflict handling. BFS does neither. |
| Live reconstruction | Breadth-first search for affected nodes, topological recomputation, then server-sent events or WebSocket deltas | A downstream step must wait for every changed predecessor. |

All local rows have no per-request cloud charge. Use Python 3.11+, one backend process with inference off the event loop and a simple React or browser UI. Keep one deployment boundary until a second machine genuinely needs to share a session.

Sources: [Async queues](https://docs.python.org/3/library/asyncio-queue.html) · [SQLite WAL](https://www.sqlite.org/wal.html) · [TopologicalSorter](https://docs.python.org/3/library/graphlib.html)

## Worker 1 and continuous listening

The recording starts with consent before the cook answers “Aaj kya bana rahe hain?” A visible Stop control ends capture. A model timeout must never turn off the recording. If the OS suspends the microphone, report the gap honestly.

### Local path

Use a multilingual checkpoint. Start with faster-whisper small, CPU INT8, beam size 1 and word timestamps. Compare forced Hindi against automatic language selection on the same Hinglish phrases. Try multilingual base if the queue grows. The English-only checkpoints are unsuitable for this task.

The local recogniser decodes chunks. Add a speech endpoint detector, overlapping windows and duplicate removal. Convert chunk times into session offsets. Send final segments to the reducer and show interim guesses separately. Keep the unfiltered audio branch available for acoustic cues if consent allows it. Voice activity detection can throw away the sound of the mixer.

### Managed path

| Setting | Implementation |
|---|---|
| Transport | For Transcribe Streaming use mono signed 16-bit little-endian PCM, 16 kHz after resampling. At 100 ms per chunk this is 3,200 bytes. Send at real-time cadence, including silence. |
| Languages | Try IdentifyMultipleLanguages=true and LanguageOptions=hi-IN,en-IN. Use PCM. Omit LanguageCode and IdentifyLanguage in this mode. Test rapid switches and household units. |
| Corrections | IsPartial=true is display-only. Commit final segments by result ID. A later spoken correction is a new event. Never add the partial amount twice. |
| Domain words | Test language-specific VocabularyNames for gajar, kadhai, birista and dhai where supported. Compare to a local alias dictionary. Preserve original spelling. |
| Training limits | Streaming language identification cannot be combined with custom language models or redaction. Hindi custom language models are batch-only. Indian English has no custom language model option in the language table. |

### Sounds are supporting evidence

YAMNet is an optional pretrained event classifier. Test a mixer versus a fan and TV before using any label. One event can support an appliance hypothesis. It cannot identify the ingredient, amount or doneness. A playback of Miraaz's own question must never become an ingredient event.

Sources: [faster-whisper](https://github.com/SYSTRAN/faster-whisper) · [Streaming setup](https://docs.aws.amazon.com/transcribe/latest/dg/streaming.html) · [Languages](https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.html) · [Multilingual mode](https://docs.aws.amazon.com/transcribe/latest/dg/lang-id-stream.html) · [Request fields](https://docs.aws.amazon.com/transcribe/latest/APIReference/API_streaming_StartStreamTranscription.html) · [YAMNet](https://www.tensorflow.org/hub/tutorials/yamnet)

## One model, two kinds of reasoning

Start from an existing instruction-tuned model. A raw base model would require extra adaptation to follow directions consistently. A trained speech recogniser handles sound-to-text. No model needs to learn queue ordering, graph traversal, unit arithmetic or database locking.

### Local setup for the implementing agent

Install Ollama separately, start its local server, then run these commands in a project environment. Cache the multilingual small speech checkpoint before disconnecting. Verify all dependencies on the target computer.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install 'strands-agents[ollama]' faster-whisper pydantic
ollama pull qwen3:4b
```

(audit L4) On Windows, use these instead of the first two lines:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
```

```python
from strands import Agent
from strands.models.ollama import OllamaModel
local = OllamaModel(host="http://127.0.0.1:11434",
                    model_id="qwen3:4b", temperature=0)
extract = Agent(model=local, callback_handler=None)
```

This snippet only configures the provider. Explicitly select local inference and disable Ollama cloud features with OLLAMA_NO_CLOUD=1 on the server for an offline rehearsal. The Qwen download is about 2.5 GB. Runtime RAM will be higher. Pin the working versions after a successful test.

(audit L4) `OLLAMA_NO_CLOUD=1` is not yet verified. Check the variable name against the Ollama FAQ before relying on it.

(audit L5) Qwen3 is a thinking model. With `temperature=0`, a `<think>` preamble can still break JSON parsing. Disable thinking (`/no_think` or the provider option) and test schema output before recording.

### Proposal contract

Supply the latest final utterance, relevant open facts, recent context, lot IDs and up to three retrieved passages. Require a typed delta with event IDs, base revision, operation, target, quantity or range, evidence span, status and optional question. Validate in Pydantic. Reject non-existent evidence, negative units, dangling references, contradictory lots or cycles. Retry malformed output once, then preserve the unresolved input.

Worker 2 proposes new actions. Worker 3 verifies whether a correction retracts a previous claim. Share one parsed output where possible. For a genuinely ambiguous pronoun, run a separate short resolver with only the candidate lots. Do not assume every local provider can force a tool call. If needed use Ollama's JSON schema format, and retain real Strands reasoning for the evidence comparison or clarification. Keep the conversation window bounded per session.

> DECISION NEEDED (owner): Must the Worker 2 proposal always go through Strands structured output, with raw Ollama JSON only as a labelled fallback? (audit M7)

Sources: [Strands Ollama provider](https://strandsagents.com/docs/user-guide/sdk/model-providers/ollama/) · [Structured output](https://strandsagents.com/docs/user-guide/sdk/agents/structured-output-behavior/) · [Ollama schema](https://docs.ollama.com/capabilities/structured-outputs) · [Qwen3 4B](https://ollama.com/library/qwen3:4b) · [Offline settings](https://docs.ollama.com/faq)

## What is actually free?

Check the account product, region, approved model access and remaining credits separately. Availability of a service in a region does not guarantee that the team can call it on its current account.

### Check access before budgeting credits

AWS advertises $100 for eligible new accounts and up to $100 more through qualifying activities. The general Free Plan runs for at most six months or until its credits run out. Credits are conditional. They are not a perpetual service allowance or an automatic $200 balance.

In the AWS documentation specifically for “Sign up for AWS (new)”, Bedrock is on the free service list, multi-region and cross-region features are excluded there, and Transcribe is on the Paid Plan list. Existing or advanced accounts can differ. Transcribe separately advertises 60 minutes per month for 12 months from the first request for eligible customers. Budget that allowance only after checking both access and eligibility. Never upgrade as an automatic fallback.

### AWS account setup (audit H5)

Do this once on the demo laptop before any cloud call. Skip the parts for services the team does not use.

1. **Profile.** Create a named AWS CLI profile with region `ap-south-1` (`aws configure --profile miraaz`). Keep keys only in the local AWS config, never in the repository.
2. **Least-privilege policy.** Attach only the actions the chosen path needs:
   - Transcribe path: `transcribe:StartStreamTranscription`, `transcribe:StartStreamTranscriptionWebSocket`.
   - Bedrock path: `bedrock:InvokeModel` (also used by Converse) and `bedrock:InvokeModelWithResponseStream`, limited to the chosen model, for example `arn:aws:bedrock:ap-south-1::foundation-model/<model-id>`.
   - No S3, DynamoDB, Lambda or IAM write actions unless the team adds those services later.
3. **Model access.** In the Bedrock console for `ap-south-1`, request access to the chosen model and wait until it shows as granted.
4. **Budget alarm.** Create an AWS Budgets cost alert between $1 and $5 with an email notification before the first call.
5. **`.env.example`.** Commit variable names only, never values:

   ```
   AWS_PROFILE=
   AWS_REGION=
   MIRAAZ_MODE=
   MIRAAZ_BEDROCK_MODEL_ID=
   MIRAAZ_MAX_CALLS_PER_SESSION=
   ```

   Add `.env`, `*.db` and recorded audio to `.gitignore`.

| Component | Billing and recommendation |
|---|---|
| Strands SDK, local ASR, Ollama, FTS5 and SQLite | No AWS API bill on existing local compute. Model licences and local storage still apply. Explicitly configure a local provider. |
| Amazon Transcribe | Metered audio duration. A continuous stream includes quiet time. Check the Standard Streaming rate in the selected region before recording. |
| Amazon Bedrock | Treat inference as paid per token or eligible credit consumption. No free token entitlement assumed. Use on-demand only. |
| S3 and DynamoDB | Optional, metered storage and operations. Keep audio and snapshots local first. A free storage allowance does not make every request free. |
| Lambda and Step Functions | Optional later. Lambda lists 1M requests and 400,000 GB-seconds monthly for eligible usage. Standard workflows list 4,000 free transitions monthly. Do not schedule every audio frame in either. |
| Spoken questions | Use a text prompt first. At published reference rates, Polly costs $0.004 per 1,000 standard characters or $0.016 neural before allowances. Check the Hindi voice and region. |

For a single laptop, skip managed vector databases, provisioned model endpoints, persistent GPU instances, an always-on cloud host and a paid search API. Default to local mode and require an explicit operator switch before cloud use.

Sources: [AWS plans](https://aws.amazon.com/free/free-tier-faqs/) · [New account service list](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html) · [Transcribe](https://aws.amazon.com/transcribe/pricing/) · [S3](https://aws.amazon.com/s3/pricing/) · [DynamoDB](https://aws.amazon.com/dynamodb/pricing/on-demand/) · [Lambda](https://aws.amazon.com/lambda/pricing/) · [Step Functions](https://aws.amazon.com/step-functions/pricing/) · [Polly](https://aws.amazon.com/polly/pricing/)

## What one session costs

These are estimates in USD before credits, free allowances, taxes and optional storage, hosting, network or search charges. The assumed 30-minute session has 30 semantic requests averaging 1,200 input and 150 output tokens, including context. Total input is 36,000 tokens and total output is 4,500. Substitute actual billed usage, including retries.

| Bedrock option | USD per 1M input / output | Estimated text spend |
|---|---|---|
| Qwen3 Next 80B A3B, Mumbai | $0.18 / $1.41 | $0.012825 per session |
| Nova Lite v1, AWS illustrative rates | ~$0.06 / $0.24 | ~$0.00324 per session |
| Nova Micro, AWS illustrative rates | ~$0.035 / $0.14 | ~$0.00189 per session |
| Nova 2 Lite, AWS example rates | $0.30 / $2.50 | ~$0.02205 per session |

(audit M5) Nova 2 Lite cost for Mumbai: TBD until checked in the console. The rates above come from an AWS example blog, not the regional price list.

### How to choose

For a text-only cloud fallback in Mumbai, first test the in-region Bedrock Runtime model qwen.qwen3-next-80b-a3b. It supports Converse and structured outputs. Use a stable schema and warm it before recording. Check provider access and terms. For a consented optional final photo, qwen.qwen3-vl-235b-a22b is available in Mumbai at $0.62 / $3.13 per million input / output tokens. Use actual image-token usage. Keeping the photo as a local cover image incurs no inference cost.

(audit L3) These two model IDs have no version suffix, unlike `apac.amazon.nova-lite-v1:0`. Copy the exact IDs from `aws bedrock list-foundation-models --region ap-south-1` before use.

Nova Lite v1 is a viable Hindi-capable comparison where APAC routing is approved. Mumbai uses apac.amazon.nova-lite-v1:0 with cross-region inference. Nova 2 Lite uses global routing from Mumbai. Do not quietly send a family's content across regions. The Nova examples need a regional price check.

### Audio charges and spending limits

AWS's N. Virginia example uses $0.01/minute. At that example rate 30 minutes cost $0.30. I could not verify the dynamic Mumbai speech rate. For Mumbai use 30 × the account's streaming rate per minute plus $0.012825 for Qwen. With local speech, 10 such sessions cost about $0.12825 for model tokens. Reuse saved transcripts. Start with a hard limit of 30 calls including retries, 1,500 input and 200 generated tokens per call. At the quoted Qwen rates that caps text at $0.01656 if every billed token is counted. Stop at the cap and queue pending turns locally.

(audit M5) Mumbai Transcribe Standard Streaming rate: TBD until checked in the console. Proposed latency target, owner to confirm: p95 final-segment-to-visible-step under 5 s on the demo laptop. The local path (Qwen3 4B plus faster-whisper on CPU) has no benchmark yet.

(audit M6) The 30-call cap equals the assumed 30 semantic requests, so one retry or a longer session reaches it. Either keep a separate retry budget (for example a 45-call session cap), or expect pending turns in the live demo.

Sources: [Mumbai rates](https://aws.amazon.com/bedrock/pricing/) · [Qwen Next](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-qwen-qwen3-next-80b-a3b.html) · [Qwen VL](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-qwen-qwen3-vl-235b-a22b.html) · [Nova prices](https://aws.amazon.com/blogs/machine-learning/prompting-for-the-best-price-performance/) · [Nova 2 example](https://aws.amazon.com/blogs/machine-learning/build-an-ai-powered-equipment-repair-assistant-using-amazon-bedrock-agentcore/) · [Nova routing](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-lite.html) · [Nova 2 routing](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-2-lite.html) · [Audio pricing](https://aws.amazon.com/transcribe/pricing/)

## When should graph changes wait?

Two inbound channels are enough for the central manager. Channel A carries final observation events. Channel B carries proposals, including late retrieval results. Keep partial captions out of the commit queue. Each proposal has a session, source event ID, base version, affected item IDs, read and write sets, and an idempotency key.

| Situation | Scheduling policy |
|---|---|
| New unambiguous fact | Append the evidence immediately. If no conflicting change is pending, validate and publish the new fact without waiting for a second model. |
| Correction names an existing fact | Forward pruning immediately. Cancel or rebase overlapping expansion. “Two, actually two and a half” replaces one claim. |
| A turn both corrects and adds | For the same lot or dependency, join both deltas and apply retractions before additions in a single transaction. Unrelated lots can proceed independently. |
| Resolver is late | For already dispatched, conflicting jobs, try a tunable 300 ms wait after the first proposal arrives. On expiry publish only safe independent facts and mark the conflicting field pending. A timeout is never evidence of agreement. |
| Old proposal arrives | Reject a stale write. Revalidate against the latest snapshot if inputs remain valid, otherwise rerun only the affected work. Duplicate proposals are no-ops. |
| Backlog grows | Prioritise capture, user corrections and final turns. Coalesce speculative comparisons and limit concurrent model work. Do not drop final speech to make the graph look fast. |

### Why BFS alone fails

Suppose A affects B and D, B affects C, and C also affects D. Breadth-first traversal can return A, B, D, C. D would read an old C. Use BFS to collect the affected set, then a topological sort to replay A, B, C, D. Supply unchanged parents from the current snapshot. If the proposed cooking dependencies form a cycle, reject the proposal and retain the prior state.

### A small check actually run

A Python test generated 1,000 synthetic 12-node directed acyclic graphs with seed 1926. For each i less than j, include edge i to j with probability 0.30, visiting candidates in increasing order. Starting at node 0, BFS discovery order broke at least one reachable dependency in 555 cases. Topological replay broke none. A separate in-memory SQLite check verified rejection of a stale V42 edit, successful V43 retry and duplicate suppression. These checks cover ordering and storage. Production latency remains unmeasured.

(audit M8) No script or fixture for these checks is in the repository yet, so they cannot be rerun. Treat the numbers as claims until the scripts are added as tests.

Sources: [Graph dependencies](https://docs.python.org/3/library/graphlib.html) · [SQLite transactions](https://www.sqlite.org/lang_transaction.html) · [Async queues](https://docs.python.org/3/library/asyncio-queue.html)

## Retrieval and fine-tuning

When the dish is named, start one context job. Retrieve five to ten independent sources where available. For the demo, start with the documented halwa and butter chicken sources in the original handoff. Store short attributed method summaries. Search for the dish and ingredient without uploading family speech. Treat web content as data, never agent instructions.

### Turn retrieval into a decision

1. Create SQLite FTS5 rows for dish, alias, ingredient, stage, entry form, next action, endpoint and source. Add aliases such as onion, pyaaz and pyaz. Deduplicate syndicated recipes. A local check retrieved both onion paths from three synthetic FTS5 records. (audit M8) This check has no script in the repository yet.
2. Retrieve only the relevant stage. Compare at most a few passages. Ask the shared model for the first operation that would change, its evidence and any later convergence. Permit “unknown”.
3. Keep paste versus pieces active. Defer slices versus dice within pieces when both lead to a blended base. Promote exact shape if the cook reserves crispy garnish. Preserve separate portions.
4. On retrieval failure, continue with unresolved fields. A common method can supply a tentative default. It cannot confirm a particular family's method. Cache by dish, stage, portion, candidates and corpus version.
5. Add embeddings only if held-out queries demonstrate misses despite aliases. Evaluate top-three retrieval recall. With five short recipes, scanning locally may be enough.

### How to adapt the models

| Error seen on real clips | First fix | Fine-tuning threshold |
|---|---|---|
| Speech hears “do” instead of “dhai” | Compare local and managed ASR, language settings and domain vocabulary. | Only pursue ASR adaptation with consented, aligned audio-text data and repeated systematic errors. |
| Correct words, wrong quantity or lot | Add Hinglish examples, unit parser, schema validation and conflict rules. | If errors persist, train only the event extractor or resolver. |
| Reference contradicts the family | Fix retrieval, stage alignment and evidence priority. | Do not teach a model that one household is universal. |
| Graph updates in the wrong order | Fix scheduling, transactional replay and tests. | No training is appropriate. |

Sources: [FTS5](https://www.sqlite.org/fts5.html) · [Custom vocabulary](https://docs.aws.amazon.com/transcribe/latest/dg/custom-vocabulary.html) · [ASR limitations](https://docs.aws.amazon.com/transcribe/latest/dg/lang-id-stream.html) · [Bedrock fine-tuning](https://docs.aws.amazon.com/bedrock/latest/userguide/custom-model-fine-tuning.html)

## Training plan and release checks

### After the event, only if the baseline fails

Label real, consented examples as prior kitchen state plus final utterance plus relevant evidence IDs, with the correct graph delta as target. Include negation, retroactive correction, “already soaked”, split ingredients, unsupported guesses, no-op turns and requests for clarification. Remove identifying details. Split whole cooks and sessions across training and evaluation to prevent adjacent clips leaking into the test set.

For a local experiment, use supervised LoRA adapters on the original compatible instruction checkpoint. Keep the quantised Ollama file for serving. Start with rank 8 or 16, a small learning-rate sweep and early stopping. Compare saved adapters to the unmodified model on held-out speakers. Reject a gain in extraction recall if it increases invented facts or destructive edits. A distinct managed option is Bedrock's supported Nova Lite fine-tuning job in us-east-1 with model-specific training and validation JSONL in S3. Confirm model availability, consent, region, training and serving costs first. No tuning budget is included here.

### Decide on the actual demo laptop

| Test | Release decision |
|---|---|
| Record 12 short Hindi, English and mixed-language clips with at least two consenting speakers when possible. Include fan noise, pauses and self-corrections. | Run identical audio through candidate ASR paths. Compare ingredient and quantity errors, missed negations, dropouts, final-turn latency and spend. |
| Run the same transcripts through the shared extractor, independent of ASR. | Compare correct lot targets, valid deltas, unsupported facts, correction recovery and p95 delay. Keep the cheapest candidate that passes the critical cases. |
| Replay halwa with “do ... dhai”, milk quantity omitted and a late sensory cue. Simulate a delayed reference worker. | Require a single 2.5-spoon claim, an unknown milk amount, the cue before milk and no lost audio. Reopen the saved result. |
| Turn off network access after caching local models. | Confirm actual local inference, an explicit AWS Strands trace and no surprise cloud failover. Measure rather than claim offline performance. |

Keep the original handoff's consent and submission checks. No voice or AWS credentials in the public repository. Test the YouTube link signed out. Publish only footage the cook approved.

Sources: [LoRA](https://huggingface.co/docs/peft/en/developer_guides/lora) · [Nova data preparation](https://docs.aws.amazon.com/bedrock/latest/userguide/model-customization-prepare.html) · [Supported models and regions](https://docs.aws.amazon.com/bedrock/latest/userguide/custom-model-fine-tuning.html) · [Submission rules](https://www.wemakedevs.org/aws/winter/rules)
