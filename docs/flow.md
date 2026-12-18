# The factory's agent flow

Status (0.3.0): **the agents exist, the local part works.** Start: in the project's chat, `/video <brief>`.
The paid part of the diagram (the spend gate, the final) is off: the budget is 0, everything is local.

| role | where | model | what it writes |
|---|---|---|---|
| Orchestrator | `.claude/commands/video.md` (the main chat) | the chat's model | `brief.md`, `log.md`, `debate.md`, `review.md`, `feedback.md` |
| Planner | `.claude/agents/planner.md` | sonnet | `plan.md`, answers in `debate.md` |
| Storyboarder | `.claude/agents/storyboarder.md` | sonnet | `storyboard.yaml`, `storyboard_sheet.png`, the project's scenes |
| Sceptic | `.claude/agents/sceptic.md` | sonnet, read-only | ≤ 5 objections a round or `ЗГОДА` |
| Reviewer | `.claude/agents/reviewer.md` | haiku, read-only | `ОК` or a list of fixes with quotes from the brief |
| Dev | `.claude/agents/dev.md` | sonnet | the render (`factory make`), fixes after QA |
| QA | `.claude/agents/qa.md` | sonnet | `qa.md`: mechanical checks + frames per scene (`factory frames`) |

All files of one video: `projects/<slug>/episodes/<id>/`.

## Full diagram

```mermaid
flowchart TD
    U([User]) -->|video brief| O[Orchestrator]

    subgraph PLAN [Planning — free]
        O --> F[Facts<br/>one agent on the cheap model, one facts.md per episode]
        F --> P[Planner<br/>brief → step-by-step plan]
        P --> C0[Sceptic: plan round<br/>wrong pictures caught before drawing]
        C0 -->|objections, once| P
        C0 --> SB[Storyboarder: skeleton<br/>existing scenes first; events bound to words]
        SB --> VW[Script: free voice into the cache<br/>runs while the scenes are drawn]
        SB --> DR[Storyboarders: one per layer file<br/>background, objects, character at the same time]
        DR --> LC[Sceptic: layer check<br/>each layer right after it is drawn]
        LC -->|defects, once| DR
        LC --> AS[Script: assemble<br/>patches, sounds, lint, picture checks by code, sheet]
        AS --> C[Sceptic<br/>looks for holes in the plan and storyboard]
        AS --> R[Reviewer<br/>plan ↔ the user's brief, texts only]
        C -->|objections: fixes by scene file| DR
        R -->|does not match: fixes| P
    end

    R -->|ok| D0

    subgraph DRAFT [Draft — local models only, $0]
        D0[Dev: local mode<br/>local TTS, local avatar, edit] --> Q0[QA<br/>plan ↔ video, artifacts, jerks]
        Q0 -->|failed: report| D0
    end

    Q0 -->|passed| H0{The user watches<br/>the draft}
    H0 -->|fixes| O
    H0 -->|ok, make the final| G{Spend confirmation<br/>estimate $}
    G -->|no| O

    subgraph PAID [Final — paid APIs]
        G -->|yes| D1[Dev: paid mode<br/>ElevenLabs + HeyGen] --> Q1[QA]
        Q1 -->|failed: re-edit without new calls| D1
    end

    Q1 -->|passed| H1{The user watches<br/>the final}
    H1 -->|ok| DONE([Done])
    H1 -->|fixes| ASK{Spend more money<br/>or finish on our own?}
    ASK -->|on our own: re-edit,<br/>paid assets are reused| O
    ASK -->|pay| O
```

## Rules the diagram does not show

0. **The storyboard is the main planning artifact.** The storyboarder turns the plan into
   `storyboard.yaml` (format: `docs/storyboard.md`), which the render takes unchanged. The sceptic
   and the reviewer look at the plan **and** the storyboard together.
0.1 **Style: a new theme or an approved one.** If the project has no approved style yet (a theme with
   `approved: false`, or no theme), the style is checked with the user **during storyboarding**:
   the storyboarder shows key frames (character, background, screens) and asks whether the direction is right,
   before the plan goes to the sceptic. Style fixes are written into the theme. When the user approves the style,
   the theme gets `approved: true` with a date, and for the next videos this step is **skipped**:
   then the usual checks of the diagram run (sceptic → reviewer → QA → the user on the draft).
1. **Loop limits.** The planner–sceptic debate: up to 3 rounds; reviewer returns:
   up to 3; QA → Dev: up to 3 tries. Limit used up → stop and ask the user with
   the whole history, not an endless loop.
2. **Money only after an explicit «да».** The confirmation gate shows the estimate. After fixes to a
   paid video the question «платим или доводим своими силами» is asked **always**, even
   if last time the answer was «платим».
3. **«On our own» after payment does not mean «from scratch».** The paid voice-over and avatar stay in the
   run; the re-edit, scene order, captions, graphics and product clips are redone for free.
   New paid calls are needed only if the **voice-over text** or the avatar scenes changed.
4. **Every step writes an artifact into the run folder**: `brief.md` → `plan.json` → `debate.md` →
   `review.json` → `draft/` → `qa_report.json` → `feedback.md` → … Any decision can be
   reproduced and explained, and a failed run continues from where it stopped.
5. **QA sees the plan, not only the video.** It checks every scene of the plan against what is in the frame, and
   separately checks the artifacts mechanically (jerks, frozen frames, black frames, desync).

6. **What is slow is done once, side by side, or by code.** Existing scenes are used first. A new scene is a
   shell with layer files: background, objects and character are drawn at the same time by different
   storyboarders, and each layer is checked right after it is drawn. Assembling the storyboard, the picture
   checks a ruler can do (plates, text, empty or frozen frames, a cropped hero) and the timing of events to the
   spoken words are code, not agents. The free voice is voiced into `.cache/draft_voice` while the scenes are
   drawn, so the draft render takes about a minute. Every review pass stays: plan round, layer checks, the
   sceptic and the reviewer on the sheet, QA of the draft, QA of the final.
7. **Working files are in English**, the user is answered in their language; voice lines, on-screen texts and
   the user's own words stay word for word (see `CLAUDE.md`).

## Decided

- **Dev** is an agent that calls deterministic code (`factory make`) and makes fixes in the storyboard
  or the project's scenes; it touches `factory/` only for a clear bug.
- **Agents** run on Claude models cheaper than the main chat's model (sonnet; the reviewer is haiku). The sceptic
  is read-only and answers briefly, but drops an objection only for an argument, not under pressure.
- **QA looks at** the frame sheet (three per scene with the lines) and the mechanical checks from `results.json`.
