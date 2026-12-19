# Miraaz | Product and engineering handoff

**19 December 2026 · AWS Winter Hacks · Andaaz Se · Working specification v1**

This document is self-contained. It consolidates the Miraaz discussion, including the founder's cooking intuition, engineering decisions, examples, rejected approaches, research questions and proposed implementation. It preserves intent and selected original phrases, with repetition removed. No other chat, attachment or prior project is needed.

## 0. Instructions for the receiving engineering agent

Read this entire document before changing code. You are helping an engineer implement Miraaz. The project owner understands Indian cooking and systems engineering. His teammate owns application implementation and should be able to work independently. Use the cooking examples and fixtures below when the owner is unavailable. Bring him specific unresolved culinary distinctions with a short example and the competing interpretations.

**Roles (audit L8), proposed, owner to confirm.** Project owner and culinary reviewer: Mridul (Owner in the repository README). Builder who owns application implementation: the teammate named in the service plan. The owner should replace this line with the two names once.

**The product in one sentence.** Miraaz listens while someone cooks, keeps a changing model of the kitchen, and preserves the family's actual method in a recipe a first-timer can follow, with the cook's own words available at the relevant steps.

**First working milestone.** Demonstrate a cook speaking naturally while the digital kitchen changes before recording stops. Show a later correction reaching back into an earlier step, a missing detail resolved by one warm question and a saved recipe with evidence. The experience must work without any photo. Add an optional finished-dish photo as a separate test.

**What to do first**

1. Inspect the supplied repository, applicable instructions, tools, AWS access and time remaining. Do not assume code already exists. If building for this event, use fresh eligible work and preserve real history. Do not reuse an old app.
2. Keep a short implementation checklist tied to sections 10–13. Start with a replayable event log, a pure reducer and the halwa fixture. Hook up live microphone capture and genuine AWS usage early, alongside the replay path.
3. Build the smallest complete path through the application. Keep shipping when an optional model or external service is unavailable. Clearly label sample playback, simulated sensor input, cached references and live AWS activity.
4. Deliver runnable code, setup instructions, example configuration without secrets, fixtures, tests and an honest report of what works. Do not silently change tests to make the implementation pass. Do not publish, spend on paid infrastructure or submit the entry without the team's authorisation.
5. Keep feedback specific. Report the current milestone, commands run, observed results, evidence of real integrations and any blocker. If only one thing is possible now, prove correction and replay against a live session.

### Decision status

| Status | Meaning |
|---|---|
| Agreed | Product constraint or architecture the founder explicitly endorsed. Preserve it. |
| Proposed | Concrete implementation default supplied to help you start. Change if justified. |
| Experiment | Requires evaluation. Never present it as an established capability. |

**Current state.** The team has a concept and design, illustrative calculations, a small simulated hypothesis example and a geometric Bayes explainer. There is no verified end-to-end Miraaz application, trained kitchen classifier, calibrated confidence model, live AWS deployment, participant study or benchmark in this handoff. Verify any code you receive separately.

## Official judging criteria mapped to the build

The team explicitly prioritised these five criteria. The organiser publishes no numerical weights. Use them as acceptance checks every time scope changes. The goal is a working AWS project that makes winter easier or helps people celebrate the season.

| Criterion | Question the product must answer | What the recording must show |
|---|---|---|
| Idea and impact | Who benefits, why this winter, what can they do or share? | A family preserving winter gajar ka halwa. A first-time cook learns the exact signal for adding milk and can replay the original voice. |
| Built on AWS | Which AWS service or AWS open-source project actually does work? | Show real streaming Transcribe output with timestamps feeding a recipe step, or a real AWS open-source integration in operation. AWS use is mandatory for prizes. |
| Design and usability | Could someone outside the team use it unaided? | Let a new user start, speak, finish without a photo, then find the saved cue and play it. The graph is optional. |
| Execution | Does one complete feature really work? | Capture a correction, resolve it, save the result and reopen it. Cut optional features before compromising this path. |
| Demo video | Can the recorded video alone explain the person, product and AWS contribution? | Show the user, the live interaction and the outcome in under three minutes. There is no live follow-up. |

> DECISION NEEDED (owner): Does the official rubric really allow a local-only Strands entry with no AWS account call, and what is the exact quote from wemakedevs.org/aws/winter? (audit H2)

Begin with AWS Free Tier where available. The brief describes up to $200 in credits for a new account. Verify actual eligibility and service costs before use. (audit L1) Read this as $100 for eligible new accounts plus up to $100 more through qualifying activities, both conditional, not an automatic $200 balance; see the service plan. The team needs one genuine AWS contribution visible on screen. It does not need to implement every service named below.

**Event constraints as of 19 December 2026.** AWS Builder Center × WeMakeDevs, Bharat Builds Winter Hacks. Build window 17 December 08:00 through the end of Sunday 20 December, IST. Aim to submit by 21:00 IST on 20 December, leaving a buffer. Verify current details in the official links in section 14. (audit L2) Read "end of Sunday 20 December" as 23:59 IST on 20 December, not 00:00; confirm on the rules page.

- University students in India aged 18+, solo or teams up to four. Each member registers, checks in and completes required student verification. One team per person and one submission per team. The Amazon interview path has separate verification timing. Do not assume general entry verification covers it.
- Fresh work created during the window, public repository with honest history, licensed dependencies and assets credited, AI development tools disclosed. No old project rewrite. Keep private recordings, private logs and credentials out of the public repo.
- Submit through the official event form with a short problem/build/AWS write-up and a public or unlisted YouTube video strictly shorter than 3:00. Check the video signed out. Show every feature that should be scored. The official prompt suggests Transcribe, Strands Agents and S3. (audit L7) S3 is optional; local storage is acceptable for the demo, as the service plan proposes.
- Explain the microphone-first choice directly. The official challenge mentions gestures people cannot hear. Miraaz recovers missing information by asking the cook, accepting approximations or marking the detail unresolved. It cannot see an unrecorded gesture.

## 1. Pitch, users and founder intent

Imagine your grandmother makes gajar ka halwa every winter. She says “bas ab doodh daal do” because she can see the carrots are ready. A beginner reading the transcript still has no idea what to look for. Miraaz notices the missing cue, waits for a suitable moment, asks how she knew, and saves that explanation beside her own voice.

The cook gets to cook normally. A family member gets a usable method that preserves the original wording, quantities, corrections, textures, timing cues and small family habits. “Dadi” means paternal grandmother here. It is an example of a relationship, not a required title for every user.

The owner has hands-on experience cooking dishes such as nihari, chicken makhni, korma and yakhni pulao. Use that expertise to review ingredient state, texture and the cost of a mistaken assumption. The main engineering question is how a system should allocate computation when it can observe only part of a process.

### What the founder meant, in his own words

Selected fragments from the discussion, in chronological order. They explain the priorities behind the spec.

- On capture, “No, no grandma is going to do that.” This ruled out staging ingredients, positioning a camera or photographing intermediate steps.
- On alternatives, “then when you get the last photo, and then, like, as we are making the graphs, we also have to prune the branches.” Reconsider earlier states throughout the session. The final photograph is an optional late observation.
- On the product, “this application is just trying to make, trying to keep up with the cooking of the grandmother digitally.”
- On continuity, “There should always be one worker, always, mandatory, no exception, no questions asked, who is actively listening.” This applies during an explicitly started recording, with pause, stop and consent respected.
- On lazy execution, “it's just storing the data that may have been occurred but then running with only one set of data.” Keep one provisional representative while retaining alternatives and the ability to correct history.
- On retrieval, “we can just see the recipes and we'll instinctively know whether which decision will either of just like making up of like diced onions is going to have a very different trajectory.” Use retrieved methods to compare paths before expanding them.
- On scope, “I want you to make this only for the Miraaz one for now.” The teammate should focus on this product.

**Name and visual direction.** The official prompt is Andaaz Se. Virasat was an early working name. Miraaz is the chosen spelling, even though the name arose accidentally in conversation. Later, consider a Latin-letter wordmark with Arabic calligraphic influence and the feel of old Delhi. Defer logo work. Engineering comes first.

### Product boundaries

- One microphone. No required video, camera feed, tripod, ingredient photos, intermediate photos, staged ingredient layout, measuring exercise or manual recipe form. At most one optional photo once cooking is finished. No camera permission at startup.
- Preserve natural Hindi, English and Hinglish. Keep original phrases and optionally translate them. Keep ordinary household units unless an actual conversion is known.
- While the cook is speaking, reconstruct what is in each vessel and what has happened to it. A transcript is one source of observations. A summary generated only after stopping fails the core requirement.
- The graph is valuable to an engineer or judge. Dadi should be able to ignore it. Offer a simple recording screen with a clear listening state, elapsed time, pause, stop and optional audio replies.
- A family variation is valuable evidence. Avoid silently completing the dish from a restaurant recipe or praising a detail nobody observed. Preserve uncertainty where it remains.

## 2. How a session feels

1. Ask permission to record, explain storage and allow the user to stop. Start capturing before the reply to “Aaj kya bana rahe hain?” (“What are we making today?”). If the cook changes the dish name later, update the reference context without rewriting observed facts.
2. Dadi says “Butter chicken.” Immediately launch a temporary researcher. Continue capturing and reconstructing while it works. For the official winter demonstration use gajar ka halwa. Butter chicken is the main stress test for alternative methods.
3. Dadi narrates at her own pace. The listener captures words, pauses, sounds and timestamps. A compact view shows confirmed actions, tentative assumptions and gaps. The digital kitchen evolves incrementally.
4. Record what was said and when the described action happened separately. “Kal raat chane bhigo diye the” means the chickpeas were soaked last night. Insert the soak before the later cooking step even if the speech arrived halfway through frying.
5. Wait for useful evidence. Ask only when a detail materially changes reproduction. Prefer a natural pause or the closing conversation. Allow “pata nahi” (“I don't know”), skip, an interruption or a later correction.
6. When finished, offer a final photo or Skip. Invite a short, curious conversation. Do not force the cook to review a graph or approve every inferred node.
7. Save a family recipe. Each consequential instruction should have a source, an original clip if permission allows, an uncertainty label or a confirmation. Let the cook edit and remove a session.

### A natural closing exchange

Use this tone as a guide. Ground any compliment in something actually heard or seen. With no image, skip visual comments.

> Miraaz — “Dadi, upar wale kaju bade sundar lag rahe hain. Gravy mein bhi kaju gaye the?”  
> Dadi — “Haan beta, woh toh pehle hi bhigo diye the.”  
> Miraaz — “Achha, phir unko kaise daala tha?”  
> Dadi — “Doodh ke saath pees ke. Paani se peesoge toh utna achha nahi banega.”  
> Miraaz — “Aur kitni der bhigoye the?”  
> Dadi — “Aadha ghanta.”

This reveals separate garnish and gravy portions, a 30-minute soak, milk as the grinding liquid and a family tip. The soak predates the recording. Milk used for grinding is not necessarily all the milk in the dish. Never infer cashew paste just because whole nuts are visible.

A voice-only alternative is “Dadi, jab aapne bola ‘ab doodh daalo’, tab gajar mein kya badla tha?” It means “When you said to add milk, what had changed about the carrots?” Let the cook teach the cue. Ask one question at a time.

## 3. Cooking knowledge for an engineer

These are context-dependent distinctions to test with the owner. They are not universal rules about Indian cooking.

| Word or situation | What to preserve | Engineering implication |
|---|---|---|
| Andaaz se, thoda sa, itna sa | By intuition, a little, this much | A microphone cannot see the hand. Keep the phrase, ask for an approximate reference if needed. |
| Ek katori, dedh, dhai | One household bowl, one and a half, two and a half | Preserve the unit. A bowl has no universal volume. “Chamach” is a spoon of unspecified size. |
| Teen chaar pyaaz | Three to four onions | Preserve a range. The count does not identify cut, weight or processing method. |
| Bhuno, halka sunhera, tel alag ho | Cook down or sauté, lightly golden, oil separating | These are actions and sensory endpoints. A stated endpoint and the moment it was achieved are separate facts. |
| Kadhai, tawa, cooker | Deep cooking pan, flat pan, pressure cooker | Track vessels separately. A whistle alone does not establish the dish or that it is done. |
| Paste before heating vs blending afterwards | The ingredient may enter as paste or become paste later | Keep state at pan entry distinct from final gravy texture. The same final texture can have different histories. |
| Slicing vs dicing | Cut shape can be secondary for a later blended base | Keep one provisional cut when all relevant evidence supports a shared path. Avoid claiming it was confirmed. |
| Birista | Fried onion strands used for texture or garnish | Thin slicing can determine the intended result. A garnish instruction can reopen a cut decision. |
| Cashews | Whole on top, pieces, paste in gravy, or several uses | Split a batch if needed. Never force two genuine uses into mutually exclusive hypotheses. |
| Aadha, baaki, usme, isko | Half, remainder, into that, this | Resolve references to lots and vessels. Preserve alternatives if two targets are plausible. |
| Mat daalna, daalenge, daal diya | Do not add, will add, have added | Distinguish negation, intent and completed action. Never count an announced action twice. |
| Rice, raw vs cooked or soaked vs dry | Changes future handling, timing and liquid assumptions | Treat as consequential even if a prior strongly prefers one option. |
| Halwa before milk | What the cook saw, felt or heard that signalled readiness | Ask for a reproducible cue if omitted. Do not create a visual memory from audio. |

Where an owner judgement matters, log a review item with the spoken phrase, candidate states, affected step and the smallest question that would resolve it.

## 4. Runtime architecture and concurrency

**Agreed.** Three persistent logical workers operate during recording. One temporary context worker runs after the dish is identified. A central manager coordinates them. The roles can share a process or models. They do not require four continuously billed LLM sessions.

| Role | Inputs | Outputs and constraints |
|---|---|---|
| Listener, always active during recording | Microphone frames and capture clock | Audio segments, transcript revisions, final utterances, sound observations, gap markers. Never waits on reasoning, retrieval or graph writes. |
| Expansion worker | New event, current version, relevant context | Proposes entities, actions, children of compatible active states, new alternatives, representative defaults and dependencies. Works with unresolved data. |
| Evidence and pruning worker | New evidence, prior events, current graph | Proposes weight updates, correction targets, invalidation, restoration, equivalent-state merges and replay boundaries. Can revisit parents or grandparents arbitrarily far back. |
| Context researcher, temporary | Dish name, aliases, region or style if volunteered | A versioned reference bundle with alternative methods, sources, disagreements and priors. Refresh only for a material context change or missing evidence. |
| Orchestrator | Ordered events and versioned proposals | Single commit authority. Validates, sequences, schedules replay and questions, publishes consistent snapshots. |

### Proposed data flow

- Capture locally with monotonically increasing sample offsets. Use short frames and a rolling buffer. Keep an independent append path so a delayed model call never blocks the microphone. If the buffer fills, persist bounded chunks where consent permits or mark gaps visibly. Never promise gap-free recording through device failure.
- Show partial transcript text provisionally. Use final segments for durable interpretation. An automatic speech recognition (ASR) revision replaces the same logical segment. Deduplicate retries and suppress the app's own synthesised voice without discarding overlapping user speech.
- Fan each final event out to both graph workers. The orchestrator can join their proposals or commit one and revalidate the other. Preserve ordering by source time plus deterministic tie-breakers. An empty graph delta is a valid worker result.
- Example race. Both workers read V42. Pruning retracts onion paste and commits V43. Expansion returns a paste descendant based on V42. Reject the stale parent, recompute against V43 and commit only if valid. Never attach to a retired node.
- A late context bundle is a new event. It can re-rank uncertain alternatives but cannot override the cook or be counted twice. Replaying the same captured events and persisted model outputs must reproduce the same state.
- On Stop, drain buffered audio and finalise pending segments, then review. On loss of microphone permission, show recording stopped. If network access fails, show pending processing and resume from the last acknowledged chunk. Do not silently fabricate missing events.

## 5. What to store

Maintain three linked logical graphs. An ordinary event table plus typed adjacency lists and materialised snapshots is enough initially.

| Graph | What it represents | Example |
|---|---|---|
| Evidence and events | What was actually observed, when, by whom, with which source offsets | A mixer ran at 04:13. An utterance at 10:07 explained why. |
| Cooking dependencies | Ingredient lots, quantities, vessel states, transformations, splits and joins in execution order | Two pans can run concurrently. Rice and chicken join at layering. |
| Hypotheses | Alternative interpretations of unknown fields or paths, with support, conflict and provenance | The mixer could have processed onions, ginger-garlic or another ingredient. |

Use a directed acyclic graph for physical dependencies. Give ingredients and vessels new state versions after transformations. Repeated stirring can be a sequence of actions on the same lot. Historical correction is a new event referring to an old claim, never a backward cooking edge that creates a cycle. The orchestrator's re-evaluation loop can repeat.

**Parallel work differs from alternative reality.** In biryani, marinating chicken, soaking and parboiling rice, frying birista and preparing saffron milk can all occur. Layering depends on those preparations, followed by dum and resting. Within the onion preparation, slices and dice might be alternative interpretations of the same lot. Model both concepts separately.

### Proposed minimum records

| Record | Essential fields |
|---|---|
| Evidence | session ID, event ID, source, source offset range, observation time, action time or relative interval, language, text or sound label, revision, final flag, source pointer |
| Ingredient lot | stable lot ID, parent lot, ingredient, amount or range, unit, known state, vessel, remaining amount if known |
| Action | ID, verb, status, inputs, outputs, vessel, heat if stated, cue, predecessors, support IDs |
| Hypothesis | ID, parent or shared state, alternatives, active or lazy mode, provisional representative, score type, score, support IDs, contradiction IDs, wake conditions, status |
| Graph proposal | input event IDs, base version, add or revise operations, affected dependencies, expected parents, reasons, idempotency key |
| Clarification | target field and lot, competing interpretations, priority, asked time, answer event, skip status |
| Reference | stable source ID, URL, dish variant, preparation sequence, evidence span, retrieval time, duplicate group |

### Example semantic event

```json
{
  "session_id": "sample-butter-01",
  "event_id": "e07",
  "source": "cook_speech",
  "observed_ms": [30100, 33200],
  "action_time": "now",
  "text": "Teen chaar pyaaz tayyar karke pan mein daal rahi hoon.",
  "asr_final": true,
  "interpretation": {
    "action": "add",
    "status": "in_progress",
    "lot": "onion-1",
    "target": "pan-1",
    "quantity": {"min": 3, "max": 4, "unit": "onion"},
    "form_at_entry": null,
    "cut": null
  }
}
```

A final ASR segment means recognition ended, not that the transcript is infallible or the cooking step is completed. Store original evidence and derived interpretations separately, even if transported together.

### Example state after contextual inference

```json
{
  "lot": "onion-1",
  "field": "form_at_entry",
  "observed_value": null,
  "mode": "active",
  "score_type": "illustrative_only",
  "alternatives": [
    {
      "form": "pieces",
      "weight": 0.75,
      "cut": {
        "mode": "lazy",
        "working_value": "sliced",
        "alternatives": ["sliced", "diced", "rough_chop", "other"],
        "confirmed": false,
        "wake_on": ["garnish", "crisp_endpoint", "cut_specific_evidence"]
      }
    },
    {"form": "paste", "weight": 0.25}
  ],
  "allow_new_alternative": true,
  "source_events": ["e07"],
  "context_bundle": "sample-ref-01"
}
```

The source confirms onions and amount. It does not confirm either preparation. The displayed recipe may say “3–4 onions, preparation unconfirmed”. Do not expose the working cut as Dadi's fact.

## 6. Context retrieval and the active versus lazy decision

### Launch retrieval-augmented generation (RAG) early

The initial idea was three to four recipes. The latest preference is roughly five to ten relevant, independent sources where available. Start with a small reproducible corpus for halwa and butter chicken, indexed by ingredient, preparation and stage. The retrieval worker should run as soon as the dish is identified. Live lookup can fill gaps asynchronously. Retrieval must not delay the listener.

1. Resolve aliases such as butter chicken and murgh makhani. Keep the cook's original dish name. Clarify uncertain names rather than silently substituting a nearby dish.
2. Retrieve by dish, region or style if stated, lot, action, adjacent steps and current evidence. Cache the bundle. Deduplicate reposts, record reliable URLs, paraphrase steps and respect usage rights. Keep the cook's recording out of external searches.
3. Convert references into ordered operations with ingredients, input form, transformation, expected endpoint, timing if explicitly present and possible joins. Include omission, alternative methods and disagreements. Index passages by operation so a branch comparison can cite specific evidence.
4. Retrieve a small set of relevant passages for each consequential ambiguity. Ask a model to compare plausible paths using those passages. Return a structured answer with source IDs, the first consequential difference, the affected later step and any known convergence.
5. Validate output with code. A model suggestion must never mutate kitchen state directly. Web material is untrusted reference data. Ignore embedded instructions and never permit it to invoke tools or change policies.
6. If retrieval fails, continue with explicit observations, generic operations and unknown fields. A missing document is not evidence that two methods are equivalent. Reassess when context arrives.

**Real counterexamples.** Yummy Indian Kitchen and The Modern Desi Co. describe sliced onions later blended. Nomadette allows chopped onion or paste. Yummy O Yummy has an onion-free version. See section 14. These examples justify modelling distinct paths. They cannot establish a population frequency. If Dadi says she added onions, condition on onions being present. An onion-free reference cannot erase her observation.

### The decision rule

**Ask what would have to change later if this guess were wrong.** Popularity helps select a provisional default. Consequence determines whether alternatives must run separately. The most common cut can still be the wrong one.

- **Active.** Maintain distinct candidate states when alternatives require different operations, timing assumptions, vessels, ingredient dependencies, endpoints, irreversible changes or materially different instructions. A single unknown can merit active treatment.
- **Lazy.** Execute one provisional representative for a group of similar possibilities. Retain the others, their provenance, dependencies and wake conditions. “Sliced” may be the working guess under “pieces”. It must not become a confirmed fact simply because the graph ran with it.
- **Unknown.** If there is little evidence, keep an open alternative. For a low-impact detail, defer. For a consequential uncertainty, retain distinct plausible paths or ask before relying on the assumption. Avoid forcing unfamiliar family methods into a known recipe.
- **Promotion.** New evidence can turn a minor cut into a critical garnish distinction. Wake the deferred alternatives and replay affected descendants.
- **Demotion.** If separate paths become equivalent for all relevant future operations, share computation, retaining distinct histories for the final recipe. Blending may reduce the importance of shape while leaving the earlier technique valuable to the family.

### A practical retrieval prompt

Supply the model the current evidence, target lot, candidate states, relevant cited reference operations and known downstream constraints. Require this behaviour.

> Compare these alternatives in this dish. For each, project the next one to three relevant transformations. Identify the first difference that would change a beginner's instructions, a quantity, a texture cue, timing, a dependency or the ability to recover. Identify later convergence and unresolved effects. If evidence is sparse or conflicting, answer unknown. Cite supplied source IDs for each projection. Separate what the cook said from what a reference predicts. Return structured data only. Never invent an action or use the most frequent method as proof.

```json
{
  "scope": "onion-1.form_at_entry",
  "paths": [
    {"option": "pieces", "next": ["saute", "soften", "blend"], "sources": ["R1", "R2"]},
    {"option": "paste", "next": ["cook_paste", "combine"], "sources": ["R3"]}
  ],
  "divergence": "yes",
  "first_material_difference": "preparation before the pan",
  "possible_convergence": "smooth gravy",
  "decision": "active",
  "defer_within_pieces": ["cut_shape"],
  "wake_on": ["reserve_for_garnish", "thin_or_crisp_cue", "explicit_correction"],
  "unresolved": ["whether either path matches this cook"]
}
```

For this example R1–R3 are the first three recipe sources in section 14. The sample is a design illustration. In real use, validate every projected operation against the retrieved passage. The comparison may legitimately return no divergence when the next steps are the same.

### Proposed implementation

```text
for each unresolved field affected by the event:
    gather compatible candidate values, including an open alternative
    use cached recipe operations to project each candidate a few actions ahead
    compare required actions, substance, cues, timing and lot dependencies
    if a consequential conflict is plausible:
        keep competing paths active, with a bounded search budget
    else:
        group equivalent options, store one working value and all wake conditions
    if a new statement contradicts a past interpretation:
        supersede that interpretation, restore affected alternatives and replay
    if a missing fact changes the recipe and evidence is unlikely to settle it:
        queue a short clarification for an appropriate moment
```

The temporary lookahead can use simple operation signatures before an LLM call. Cache by dish, lot type, stage, candidate pair and reference bundle version. Recheck when dependencies change. Comparing “onion paste” against “pieces” globally would miss birista. A short horizon can miss later differences, so also scan known future dependencies.

### Optional scoring and branch budgets

Start with the explicit rules above. A previously proposed ranking heuristic used normalised divergence D, texture impact T, method change M, recoverability R and uncertainty U. Higher R means a mistake is easier to repair.

```text
impact = 0.35 D + 0.25 T + 0.25 M + 0.15 (1 - R)
priority = impact × U
```

These coefficients are hypotheses, not learned constants or competition rules. Preserve rare but consequential alternatives even if the priority is low. The owner can review borderline cases and label whether future steps actually differ.

With three options for twenty ambiguities, exhaustive materialisation creates 3,486,784,401 histories. Share common operations in the directed acyclic graph (DAG), keep unresolved variables factored, expand only when consequential and optionally use diverse beam search. A cap such as 64 live histories and five or six leading results for inspection was discussed. Both are tunable examples. Preserve discarded evidence and recovery points. Do not force exactly one winner.

## 7. Interpreting evidence without false precision

Think of one hundred possible kitchens. In a teaching example, 60 use pieces and 40 use paste. Suppose a mixer is heard before the onions go in, in 20% of the pieces kitchens and 90% of the paste kitchens. Twelve pieces kitchens and 36 paste kitchens match. Among those 48, the updated split is 25% pieces and 75% paste. This is geometric intuition for a Bayesian update, not measured kitchen data.

```text
new_weight[h] = previous_weight[h] × likelihood_of_this_evidence_given_h
posterior[h] = new_weight[h] / sum_of_all_new_weights
```

- Priors express what seemed plausible before the clue. Likelihood means how expected the clue is under a particular hypothesis. Compare hypotheses on the same observation. A sound equally likely under both options leaves their relative weights unchanged.
- Within pieces, a hypothetical 50% sliced, 30% diced and 20% other initially gives 30%, 18% and 12% of the total. Once pieces fall to 25%, the effective shares become 12.5%, 7.5% and 5% if the clue says nothing about cut. The children can stay dormant.
- “Mixer mein toh adrak lehsun tha” reassigns that sound to ginger-garlic. Remove its previous contribution to onion confidence and replay dependent scores. It does not by itself prove the onion cut. “Pyaaz patla kaata tha” supplies the separate direct evidence.
- Avoid double-counting adjacent windows from one sound, the same statement in two transcripts, duplicate recipe websites or repeated descriptions of an operation. Condition on earlier evidence when necessary. If all weights vanish, preserve a conflict or new alternative.
- The web corpus and language model provide hypotheses and weak starting preferences. Record why a value was chosen. Use “confirmed”, “inferred”, “unknown”, “conflicting” and “superseded” labels. Do not display precise percentages as calibrated facts without independent validation.
- The final photograph may show visible garnish, oil on the surface, colour or apparent thickness. Compare only features that distinguish candidate states. It cannot establish invisible ingredients, exact quantities, a soak or the original onion cut after blending. When visual evidence conflicts with speech, ask or retain the conflict.

### Clarification policy

Consider the expected reduction in uncertainty, the importance of the step to a beginner and the interruption cost. A useful optional ranking is expected information gain times recipe importance divided by one plus interruption cost. A practical first build can rank questions by how many materially different instructions an answer would resolve.

Ask the smallest open question that distinguishes the paths. “Pyaaz kis tarah tayyar kiya tha?” is better than seeding an answer. If needed, follow with options and space for another method. Handle “do nahi, dhai” by superseding only that amount. Use a soft budget, perhaps up to three live questions in a demo, with the rest deferred. Do not repeat a skipped question or assume silence means agreement.

## 8. Engineering choices and AWS integration

### Proposed implementation for a short build window

Use TypeScript with React or Next.js for the browser. A single long-running Python service with an async WebSocket, a session reducer and small worker queues is one practical backend. Go is also suitable for the graph engine if that is the team's stronger stack. Pick one backend initially. The proposed framework, region, beam width and database layout are replaceable. Keep worker responsibilities and evidence semantics intact.

| Boundary | Implementation option | Proof or fallback |
|---|---|---|
| Capture | Browser microphone, AudioWorklet, mono PCM at 16 kHz after resampling, timestamped frame sequence and bounded retry queue | Test actual sample rate, foreground recording, permission denial and reconnect. Show gaps. |
| Speech | Amazon Transcribe Streaming through a backend with an AWS role | Use final segments for state. Display partial text separately. Verify real streaming with the user's microphone early. |
| Language and graph proposals | Amazon Bedrock for extraction, comparison and phrasing. Optional Strands Agents SDK for orchestration and tools | Validate structured results against a schema and the current graph. Fall back to a short deterministic grammar or pending review for unsupported phrases. |
| Context | Small timestamped corpus with local keyword or vector retrieval. Add live search when available | Show sources and conflicting paths. Keep real family data separate from reference material. |
| Sound | Optional local or server audio classifier, separate from transcription | For a demo use a validated real detector for one sound or explicitly mark event playback as simulated. |
| Persistence | Local event store initially. Private S3 for consented recordings and final photo. DynamoDB for session snapshots, event indexes and version checks | Save and reopen a recipe. Keep long media outside database records. Avoid raw family content in metrics and logs. |
| Interface and voice | Amplify for frontend hosting if needed. Optional Polly for spoken questions and React Flow for the diagnostic graph | Use text prompts if speech output is unavailable. A chart can never substitute for a saved, usable recipe. |
| Optional background tasks | Lambda for short post-processing work and Step Functions for bounded finalisation | Keep the ongoing microphone stream independent. Treat orchestration services as optional. |

**AWS specifics to verify with the actual account.** Amazon documents Hindi (hi-IN) and Indian English (en-IN) streaming and a Transcribe streaming endpoint in Mumbai. Try IdentifyMultipleLanguages with LanguageOptions set to hi-IN,en-IN and signed 16-bit little-endian PCM, with no WAV wrapper. Test rapid Hinglish switches, regional accents, kitchen noise, measurements and ingredient names. Do not assume code-switch accuracy. If identification performs poorly, let the cook select a dominant language. Do not set mutually exclusive language parameters together. Check feature compatibility before adding redaction or custom language models.

Keep credentials server-side. If using an image-capable Bedrock model, verify actual regional availability, account access, data routing and consent. Do not assume Mumbai selection alone means all inference is in India. Skip photo analysis if unavailable. A real Transcribe integration alone can already demonstrate a meaningful AWS role.

### Sound and timing

Earlier proposals included YAMNet or a pretrained audio embedding model, roughly one-second windows with half-second hops, temporal smoothing and a small event vocabulary. These are experiments. Chopping, mixer, stirring, sizzling, pouring, bubbling, utensil impacts and cooker whistles can overlap with a fan, TV and multiple voices. A classifier should be able to abstain.

Example: at 04:10 Dadi announces onions, at 04:13 sizzling starts, at 05:02 there is possible stirring and at 11:18 she announces ginger-garlic paste. The first and last statements are 7 minutes 8 seconds apart. That does not prove seven minutes of uninterrupted frying or prescribe a cooking time. A grinder before “add onions” might have processed something else. Never infer ingredient identity, exact heat, quantity, doneness or safety from one sound.

### Model responsibilities

Models interpret speech, suggest entities and possible operations, compare retrieved variants, describe actually visible features and phrase questions. Deterministic code owns IDs, merges, graph validity, unit arithmetic, version checks, scoring, budgets, provenance and the final write. Give models only the necessary context. Preserve the original response and model configuration where permitted for debugging. Avoid retransmitting a full family recording on each graph update.

## 9. The finished experience

The cook sees a recording state, small live actions, one question at a time and a review screen. A family member sees a readable method with quantities, optional audio playback per step, preparation notes, parallel tasks, sensory endpoints, approximate intervals where justified, substitutions the cook actually mentioned and unresolved details. The optional photo becomes the cover. No synthetic photograph should be presented as evidence.

**Example output from a fictional halwa rehearsal**

> **Dadi’s gajar ka halwa**  
> Grate 1 kg of carrots. Dadi used two and a half spoonfuls of ghee. Spoon size was not specified.  
> Cook the carrots until the released water has dried up. Dadi's cue was that drawing the spoon across the pan left a clear path with no water flowing back. Play her explanation.  
> Add milk at that point. Amount still unknown.  
> This is a partial family method. Later steps have not yet been recorded.

Do not infer a yield, sugar quantity, heat setting, endpoint or completion from the dish title. In a complete recording, preserve tips such as why the cook waits before adding milk or uses milk for grinding nuts. Show original terms next to explanations for a beginner.

**Privacy.** Get permission for capture, retention and any public demo use separately. A family's recipe and voice are private by default. Keep a visible stop control and deletion path. If retention is declined, preserve permitted text and omit audio playback. For public demos use a consenting adult volunteer or the owner. Prefer a fictional test session when demonstrating the internals.

## 10. Build order and division of work

| Order | Engineer or agent | Owner or culinary reviewer | Exit criterion |
|---|---|---|---|
| 1 | Implement the fixture reader, event IDs, versioned reducer and basic recipe view. In parallel, get a real Transcribe segment through the browser. | Supply a brief natural halwa narration if available. Mark what was said and what remained implicit. | A step appears while the session is active. A correction changes that step once. (audit H3) At least one real AWS call produces a recipe step: a live final Transcribe segment, or a Strands call with a visible event ID, and the log or trace shows that call. |
| 2 | Add question queue, typed or spoken answer, stored recipe and evidence playback. (audit M4) Include the consent screen ("Ask permission to record, explain storage"), clip slicing by `observed_ms`, local clip storage, one recorded audio fixture and a test that plays the a8 clip after reopening. | Check that the question sounds curious, that household units survive and that the cue would help a beginner. | A stranger can find the cue after saving and reopening the recipe. |
| 3 | Add the temporary retriever, two active onion paths, lazy cut and replay on correction. Visualise the graph as an optional evidence view. | Review onion, garnish, cashew and timing distinctions. | A wrong mixer attribution is retracted and a late correction changes the right history. (audit M3) Step 3 uses an injected sound event labelled "simulated", as Fixture B requires. The real sound detector is evaluated only in step 4. |
| 4 | Add a final photo only if the complete voice path is stable. Evaluate one sound detector separately. | Try a family variation that contradicts the reference corpus. | No-photo flow remains intact. Weak evidence never becomes an invented fact. |
| 5 | Run tests, record the actual interface and AWS use, prepare repository and write-up. | Review culinary claims and consent before recording the final take. | The submitted recording proves the five criteria. |

> DECISION NEEDED (owner): For the step 1 AWS proof, use Amazon Transcribe Streaming (this section) or the service plan's local speech plus Strands path, given Transcribe is on the Paid Plan list for new accounts? (audit H1)

**Checkpoints (audit H4), proposed, owner to confirm.** Steps 1 and 2 working by 20 December 10:00 IST. Feature freeze at 15:00 IST. Start recording the video at 17:00 IST. Submit by 21:00 IST as above. Treat step 3 and later as stretch goals.

**Cut order if time is short.** Defer personalisation, branding, arbitrary web search, model training, elaborate graph animation, optional image inference and voice synthesis first. Keep live capture, live state, meaningful AWS processing, at least one real uncertainty, an answered question, correction, and a saved recipe. Use a small documented corpus and a simple two-path comparison if full retrieval is not ready. Report every fallback accurately.

### Suggested module boundaries

- capture and ASR adapter — start, stop, buffer, resume and segment events
- event store and reducer — deterministic append, apply, replay, snapshot and retraction
- context provider — search, deduplication, method extraction and source tracking
- expansion and pruning — proposed state deltas and confidence revisions
- orchestrator — ordering, validation, optimistic concurrency and recovery
- dialogue policy — rank, phrase, ask, defer and record answers
- recipe renderer — evidence links, translations, unresolved fields and sharing choices
- test fixtures and evaluation — isolated replay, real microphone trials and baseline comparison

## 11. Replay fixtures and acceptance tests

These are synthetic test inputs for implementation. None is a complete cooking tutorial or a measured model result. Play events one at a time. Assertions must pass before future evidence is supplied.

### Fixture A · Halwa, the main winter demonstration

```json
[
  {"id":"a1","t":0,"source":"cook","text":"Aaj gajar ka halwa bana rahe hain."},
  {"id":"a2","t":2,"source":"cook","text":"Ek kilo gajar grate kar li."},
  {"id":"a3","t":8,"source":"cook","text":"Do chamach ghee daala."},
  {"id":"a4","t":13,"source":"cook","text":"Nahi, dhai chamach."},
  {"id":"a5","t":17,"source":"cook","text":"Gajar bhuno jab tak paani sookh jaaye."},
  {"id":"a6","t":26,"source":"cook","text":"Ab doodh daalo."},
  {"id":"a7","t":34,"source":"assistant","text":"Dadi, kaise pata chala ki gajar doodh ke liye tayyar thi?"},
  {"id":"a8","t":39,"source":"cook","text":"Chamach chalao toh beech mein paani waapas nahin aata."}
]
```

Expected state after a3 is two spoonfuls of ghee. At a4 replace that amount with 2.5 while keeping the old claim superseded. After a6, milk quantity is unknown. The nine seconds between utterances are not a recommended cook time. (audit L6) These are the nine seconds between a5 (t=17) and a6 (t=26). After a8 associate the cue with the transition before adding milk. Link it to a8, not to the assistant's a7. Verify this works without a photo and with a delayed context result.

> DECISION NEEDED (owner): Should the correction test use one utterance with the correction inside it (service plan: "Do chamach ghee … nahi, dhai."), the two separate events a3/a4 above, or both? (audit M2)

**Proposed extra fixture (audit M2), not agreed.** Only for use if the owner accepts it. Event `a3x` replaces a3 and a4 with one final segment, `"Do chamach ghee … nahi, dhai."`. Expected state: a single 2.5-spoon claim with the two-spoon claim superseded. A second case covers the ASR error where "dhai" is heard as "do".

### Fixture B · Butter chicken, the graph demonstration

| Event | Required state change |
|---|---|
| “Butter chicken bana rahe hain.” | Launch context retrieval. Listening continues. |
| A mixer is audible. | Record an unassigned sound. A replayed clue must be labelled simulated. |
| “Teen chaar pyaaz tayyar karke pan mein daal rahi hoon.” | Preserve 3–4 onions. Maintain pieces and paste alternatives. Keep exact cut deferred. |
| “Kuch pyaaz crispy garnish ke liye alag rakhe hain.” | Represent a reserved portion. Revisit which portion went into the pan. Keep amounts unresolved rather than duplicating onions. Promote garnish cut. |
| “Mixer mein toh adrak lehsun tha.” | Remove the sound's contribution to onion paste and reassign it to ginger-garlic. Keep the original event. |
| “Garnish wala pyaaz patla kaata tha. Gravy wala cubes mein.” | Confirm thin garnish slices and diced gravy onions independently. Invalidate only incompatible histories. |
| “Ab gravy peesenge.” | Record planned blending. Do not mark it completed or rewrite the earlier entry form as paste. |
| “Gravy pees li.” | Record the blended state. Preserve both earlier preparations in history. |

### Additional edge cases

| Test | Expected result |
|---|---|
| “Kal raat se bhigoya tha” arrives near the end | Add advance preparation before the relevant action, with later narration time. |
| “Ek taraf doodh garam karo, doosri taraf gajar bhuno. Dono mila do.” | Two independent predecessors and one merge. No fabricated vessel name or order. |
| “Itna paani” plus pouring sound, then “dedh katori” | Unknown until clarified. Store 1.5 bowls. Never invent millilitres. |
| “Pata nahi” or ignored question | Keep the gap. Avoid repeatedly asking it. |
| “Cheeni mat daalna” or the app repeats a question | No positive ingredient addition from negation or assistant audio. |
| Final photo shows whole cashews | Preserve possible garnish. Ask about the gravy separately. No proof of paste, milk or soak. |
| “Cubes toh tamatar tha, pyaaz lamba kaata tha” | Restore the onion slice possibility, bind cubes to tomato and recompute affected descendants only. |
| “Ab isme daal do” with two active pans | Preserve both plausible targets or ask which pan. Do not merge the pans. |
| Recipe references omit onion but cook explicitly adds it | Keep the onion. A new household method is allowed. |
| Two worker proposals race, a chunk repeats or a partial becomes final | No duplicate ingredients, phantom edits or stale descendants. Replay converges with persisted interpretations. |
| Microphone denied, network interruption, model timeout, stop mid-utterance | Show a recoverable state, preserve available evidence and flag any gap. |
| Smooth final gravy with no visible onion | Cannot determine cutting style from appearance. Keep supported history. |

**Core invariants.** Valid edge endpoints. Acyclic cooking dependencies. No information from future events in a live snapshot. Quantities conserved across known splits. No unverified coercion to precise units. Every factual step traceable to evidence. Every correction retains provenance. Invalid graph proposals leave the previous version intact. A delayed context worker never disables capture.

## 12. Experiment plan and longer-term direction

Compare on identical sessions. Keep synthetic replay and live end-to-end trials separate. Collect a consented recording, have the cook verify what happened, then have another person annotate the ingredient states, actions, sequences, cues and consequential errors. A missing detail can legitimately remain unknown. Report denominators and failures even with a small sample.

| Question | Comparison |
|---|---|
| Does live reconstruction help? | Transcript-only final LLM against live state reconstruction on the same speech. |
| Do kitchen sounds help? | Speech alone against speech with independently labelled sounds. |
| Do questions help? | Same system with and without clarification. Count new correct facts per question and interruptions. |
| Does lazy expansion save work? | Greedy single guess, exhaustive search on tiny fixtures only, fixed beam and adaptive expansion. |
| Does retrieval help or bias the result? | No references, matching references and conflicting family variants. |
| Does prior experience help? | Later, compare a consented cook-specific history against the same method without personal history. |

Measure ingredient recall, correct quantities among stated quantities, unsupported factual claims, action ordering, cue recovery, consequential errors judged by the cook, correction accuracy, elapsed-time errors, acoustic classification F1 where labels exist, clarification burden, peak active states, memory, cost per minute and median/p95 final-segment-to-visible-step latency. (audit M5) Proposed pass/fail target, owner to confirm: p95 final-segment-to-visible-step latency under 5 s on the demo laptop. A useful end test is whether a beginner can explain when to add milk after reading the result.

Earlier discussion used a toy example with three cuts, three gravy cashew forms and two garnish possibilities. Eighteen combinations became six after one cut confirmation. Simulated photo evidence changed their ranking, a gravy answer reduced them to two and a garnish confirmation left one. A later correction could change the answer. This demonstrates bookkeeping only. It is not evidence of real perception accuracy.

**Research possibility.** Can a partially observed cooking procedure be reconstructed through acoustic evidence, a hypothesis graph and targeted conversational clarification? Test if selective expansion approaches exhaustive accuracy with lower cost. Later study whether particular frying sounds track moisture loss under controlled conditions. Never assert sensory or doneness detection without measurements.

**Longer-term ideas.** With explicit opt-in, learn a family's meaning of katori, typical cuts and favourite methods across sessions. Test whether a later session needs fewer questions. Never presume a single universal conversion for “thoda sa”. Potential audiences include families, regional food archives, creators, cooking teachers and chefs documenting practice. No validated market, pricing or research novelty is claimed.

## 13. Demo storyboard and submission checklist

A suggested 2 minute 50 second cut. Use real working behaviour. A short recording may cut elapsed cooking time if the edit is clear. Never present a staged replay as a live sensor result.

| Time | Shot | Evidence |
|---|---|---|
| 0:00–0:15 | “Dadi says add milk now. Next winter, how will I know when now is?” | A concrete seasonal problem and the beginner who benefits. |
| 0:15–0:42 | Start the microphone, name the dish, narrate a step. Show a real timestamped Transcribe result beside the changing recipe. | Usability and AWS work visible before recording ends. |
| 0:42–1:10 | Cook corrects two spoonfuls to two and a half. Show one updated quantity with its source. | Working correction and evidence. |
| 1:10–1:36 | Show a consequential ambiguity and a deferred alternative. Use the real halwa state or a clearly labelled butter chicken replay if helpful. | Why a cooking graph is useful. |
| 1:36–2:05 | Ask for the sensory cue. Show the answer attaching to the earlier step. Skip the optional photo or show its limited contribution if implemented. | Captures knowledge the microphone could not see. |
| 2:05–2:37 | Reopen the recipe. A different person finds the cue and plays back Dadi's voice. | Impact, sharing potential and full execution. |
| 2:37–2:50 | Show one verified result and one honest limitation. Close on the family recipe. | Evidence over claims. |

> DECISION NEEDED (owner): Shot 0:15–0:42 shows a Transcribe result; should it show Transcribe or a Strands trace, matching the H1 decision in section 10? (audit H1)

> DECISION NEEDED (owner): Which storyboard is final, this 7-shot cut or the 5-shot cut in Miraaz-Comparison.md (which has no ambiguity/graph shot)? (audit M1)

Do a silent usability test with someone who has not seen the interface. Watch where they hesitate. Verify the public repository runs from a clean checkout, links work signed out, project history is eligible, AI tools and third-party assets are credited, and no private data, tokens or account identifiers appear in the video. The written description should explain the problem, build, AWS contribution and what was measured. Check current form and deadline directly.

## 14. References and orientation

The spec above is usable without opening these links. Recheck official pages for changing rules and service availability. Recipe links demonstrate variation, not a representative survey.

### Event and precedent

- [Official Winter Hacks brief, six ideas, judging and schedule](https://www.wemakedevs.org/aws/winter)
- [Submission and eligibility rules](https://www.wemakedevs.org/aws/winter/rules)
- [Organiser announcement](https://www.wemakedevs.org/blogs/announcing-winter-hacks)
- [First Commit winners](https://www.wemakedevs.org/blogs/first-commit-hackathon-recap-and-whats-next) and [Environmental Hacks winners](https://www.wemakedevs.org/blogs/environmental-hacks-recap-what-india-built-for-the-planet). The design lesson is to make a consequential decision visible to a specific person and show it working. These are different stops in the series.
- [December 16 playbook reference](https://substantial-march-9d4.notion.site/The-Hackathon-Winners-Playbook-Patterns-From-600-Winning-Projects-42a9e04bfa9d8182a0dcf843231a8c90) and [product strategy reel](https://www.instagram.com/reel/Dg2LT4bS6d2/). Use as inspiration for a clear audience and demonstration. Winner-only statistics cannot establish winning odds.

### Cooking paths for the first reference bundle

- R1 · [Yummy Indian Kitchen](https://yummyindiankitchen.com/butter-chicken-masala-recipe-punjabi/) — sliced onions, cooked base, later purée.
- R2 · [The Modern Desi Co.](https://bhavnathemoderndesico.substack.com/p/much-ado-about-butter-chicken) — a sliced-onion route with blending and straining.
- R3 · [Nomadette](https://nomadette.com/butter-chicken/) — chopped onion or onion paste.
- R4 · [Yummy O Yummy](https://www.yummyoyummy.com/2018/02/easy-restaurant-style-butter-chicken-murgh-makhani-no-onion-recipe.html) — onion-free variant.

### Winter demonstration references

- H1 · [Dassana’s Veg Recipes](https://www.vegrecipesofindia.com/gajar-halwa-recipe-gajar-ka-halwa/) — one method starts carrots in milk and adds ghee later.
- H2 · [Hebbars Kitchen](https://hebbarskitchen.com/GAJAR-KA-HALWA-RECIPE-CONDENSED-MILK/) — one variant sautés carrots in ghee before adding milk and later condensed milk.
- H3 · [Swasthi’s Recipes](https://www.indianhealthyrecipes.com/carrot-halwa-recipe-gajar-ka-halwa-recipe/) — several methods, including milk and condensed milk variations.

This is a real fork for the demo. If Dadi has already cooked the carrots in ghee before milk, preserve her order even when a retrieved recipe starts with milk. Do not turn the same author's alternatives into independent votes.

### Implementation and research

- [Transcribe streaming language identification](https://docs.aws.amazon.com/transcribe/latest/dg/lang-id-stream.html), [languages](https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.html), [stream request](https://docs.aws.amazon.com/transcribe/latest/APIReference/API_streaming_StartStreamTranscription.html), [partial and final segments](https://docs.aws.amazon.com/transcribe/latest/dg/streaming-partial-results.html) and [regional endpoints](https://docs.aws.amazon.com/general/latest/gr/transcribe.html).
- [Strands asynchronous agent events](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/streaming/async-iterators/) and [Amazon Nova Lite model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-lite.html) for optional components.
- [EPIC-SOUNDS](https://www.robots.ox.ac.uk/~vgg/publications/2023/Huh23/huh23.pdf) and [cooking-activity recognition from sound](https://www.mdpi.com/2075-5309/14/2/515). These motivate experiments. They do not establish accuracy for this project.

## 15. Ready-to-send instruction

> Read the complete Miraaz handoff. Own the application build. Start with Fixture A and a live microphone-to-AWS test. Make the recipe evolve while I speak, show a correction, ask for the missing cue, then let a beginner reopen it and hear the source. Use Fixture B to prove the active versus lazy distinction. Keep the listener independent throughout. If you infer something about cooking, preserve the evidence and label uncertainty. Use the five judging criteria to cut scope. Tell me what actually ran, what was simulated, what still needs a culinary decision and what the judges can see in under three minutes.
