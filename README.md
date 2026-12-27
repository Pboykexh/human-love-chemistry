# Is Love a Temporary Psychosis? — Chemistry, Biology and Maths

**Short answer: no — not literally, and this project does not prove that it is.**

What this project *does* show, with a runnable mathematical model, is why the
metaphor feels true: early romantic attraction can temporarily produce a
cluster of features — intense reward salience ("wanting"), arousal, intrusive
preoccupation, stress, and a dip in calm appraisal — that partly overlaps
features discussed in psychosis research, especially *aberrant salience*.
The cluster is driven by social input, amplified by uncertainty, and it
**decays** when the input stops or becomes secure. That is the honest version
of "temporary psychosis": a temporary, input-driven, salience-heavy state —
not a clinical psychosis.

> Psychosis, clinically, involves impaired contact with shared reality:
> hallucinations, delusions, and/or disorganised thought, speech or behaviour.
> None of those are modelled here, none follow from a high score here, and
> nothing in this repository diagnoses any person. If someone is hearing
> voices, holding fixed false beliefs against clear evidence, or cannot
> function, that is a health matter for a clinician — not a love metaphor.

## The idea in one picture

Love is modelled as seven coupled quantities changing over days. Fast
variables (arousal, stress) spike in days; medium variables (reward,
intrusion, appraisal) move over weeks; attachment moves over months.
Uncertainty is the fuel of obsession; secure intimacy is the fuel of
attachment. Remove the input and every fast term relaxes back to baseline —
that relaxation is the maths behind the word "temporary".

| Variable | Biological analogy (proxy, not measurement) | Typical timescale in model |
|---|---|---|
| `reward` | Dopamine-linked wanting / incentive salience (VTA, caudate) | half-life ≈ 9 days |
| `arousal` | Norepinephrine/adrenaline-linked activation, racing heart, poor sleep | ≈ 3 days |
| `intrusion` | Intrusive, obsessive thinking about the beloved | ≈ 13 days |
| `attachment` | Oxytocin/vasopressin-linked bonding, calm affiliation | ≈ 50 days |
| `stress` | Cortisol / HPA-axis-linked strain | ≈ 4 days |
| `appraisal` | Prefrontal reality-testing, perspective, inhibition | recovery ≈ 12 days |
| `familiarity` | Habituation: novelty falls as contact becomes predictable | weeks |

Half-lives are `t½ = ln 2 / k` for each decay rate `k`. They are chosen to be
plausible orders of magnitude for a teaching model, **not fitted to patient
or lover data**.

## The maths

State `x = (R, N, I, O, C, A, H)` = reward, arousal, intrusion, attachment,
stress, appraisal, familiarity. Social inputs `u(t)` are contact,
uncertainty, intimacy, separation and support, each in `[0, 1]`.

```text
novelty       = contact · (1 − 0.55·H/(0.35+H))
reward drive  = novelty · (0.65 + 0.55·uncertainty) + separation craving

dR/dt = −kR(R−R0) + aR · reward drive · (1−R)
dN/dt = −kN(N−N0) + aN · (0.7·contact + 0.6·uncertainty·R) · (1−N)
dI/dt = −kI·I     + aI · (R·uncertainty + 0.8·separation·O) · (1−I)
dO/dt = −kO(O−O0) + aO · intimacy · (0.35+0.65·contact) · (1−O) − …
dC/dt = −kC(C−C0) + aC · (uncertainty·R + separation·(0.35+O)) · (1−C)
dA/dt = recovery(support, attachment)·(A0−A) − suppression(R, I)·A
dH/dt = kH · contact · (1−H) − forgetting · H
```

Three structural choices do the explanatory work:

1. **Every fast variable has a negative decay term.** With no input, the
   only fixed point is baseline, so the intense state cannot sustain itself.
   "Temporary" is a theorem of this system, not a slogan.
2. **Intrusion needs reward × uncertainty.** The same beloved, with the
   uncertainty resolved, produces attachment instead of obsession. This is
   why hot-and-cold signals are more maddening than steady affection.
3. **Attachment is slow and appraisal-protecting.** Bonding accumulates over
   months (`kO` is the smallest rate) and, in the model, speeds appraisal
   recovery — secure love literally restores perspective.

Derived indices (all in `[0, 1]`):

```text
limerence               = σ(3.2R + 2.3I + 1.3N + 0.9C − 2.4A − 2.3)
craving                 = R · (0.4 + 0.6I)
attachment index        = O · (0.55 + 0.45A)
psychosis-like overlap  = 0.30R + 0.30I + 0.20(1−A) + 0.20N
```

The last index is named carefully. It averages four *non-specific* features.
It has no hallucination, delusion or disorganisation term — a test in this
repo (`test_overlap_index_has_no_psychosis_symptom_terms`) guards that
boundary in code.

## What the simulations show

Seeded, deterministic, reproducible (`python simulations/run_simulations.py`):

| Scenario | Peak limerence | Peak overlap* | Final attachment | Final appraisal | Final overlap* |
|---|---:|---:|---:|---:|---:|
| Baseline (no one) | 0.03 | 0.11 | 0.10 | 0.85 | 0.10 |
| Reciprocated, increasingly secure (240 d) | 0.63 | 0.53 | 0.69 | 0.67 | 0.41 |
| Intermittent / uncertain (240 d) | 0.69 | 0.56 | 0.33 | 0.64 | 0.52 |
| Rejection after a bond (300 d) | 0.63 | 0.53 | 0.11 | 0.85 | 0.12 |
| Secure long-term (365 d) | 0.23 | 0.35 | 0.68 | 0.72 | 0.34 |
| No-contact decay from an intense state (180 d) | 0.96 → | 0.80 → | 0.13 | 0.85 | **0.10** |

\* "psychosis-like overlap" analogy index — not a psychosis score.

Findings worth noticing:

- **Uncertainty, not contact, sustains obsession.** Mean intrusive thinking
  over days 30–180 is **0.59** under intermittent signals vs **0.25** under
  reciprocated ones, even though total contact is lower. Mean stress is
  0.47 vs 0.25. The maths says: ambiguity is the drug.
- **The intense phase peaks early and passes.** In reciprocated love,
  limerence peaks around day 29 (0.63) and falls to 0.34 by day 240 while
  attachment climbs to 0.69. Attraction hands over to bonding.
- **Rejection spikes, then heals.** After separation at day 75, craving
  rises 0.32 → 0.45 and stress 0.23 → 0.59 within a week; by day 300 the
  overlap index is back to 0.12, near baseline.
- **Decay is fast once input stops.** From a maximally intense state with
  no contact, overlap falls 0.80 → 0.34 in 14 days → 0.18 in 30 days →
  baseline by ~60 days, and appraisal recovers 0.45 → 0.85. A state that
  needs constant input and collapses without it is not a self-sustaining
  illness process in this model.
- **Secure love looks different in kind.** High attachment (0.68), low
  intrusion (peak 0.11), appraisal largely intact (0.72). Whatever early
  limerence resembles, mature attachment does not resemble it.

Plots: `results/plots/01`–`05`. Data: `results/data/summary.csv` and one
time-series CSV per scenario.

## The biology, honestly

What is reasonably supported:

- **Reward wanting.** People intensely in love show activation in
  dopamine-rich reward/motivation regions (ventral tegmental area, caudate)
  when viewing the beloved (Aron, Fisher and colleagues, 2005, 17 people).
  Early love behaves like a motivational drive — wanting, not just liking.
  Caveat: fMRI measures blood flow, not dopamine, and samples are small.
- **Intrusive thinking.** A much-cited 1999 study (Marazziti and colleagues)
  found lower platelet serotonin-transporter density in 20 people newly in
  love, similar to 20 unmedicated OCD patients, returning toward normal a
  year later. Caveats: tiny, old, peripheral (platelet) measure, and later
  reviews conclude low serotonin in love is **not** established. Treat
  "serotonin = obsession chemical" as a hypothesis, not a fact.
- **Attachment.** Oxytocin and vasopressin are implicated in pair-bonding,
  largely from animal work plus human correlational/intranasal studies with
  mixed, context-dependent effects. Oxytocin is not a simple "trust hormone".
- **Stress and arousal.** Early love is often accompanied by raised cortisol
  and sympathetic arousal in some studies; findings vary by phase and sex.
  Norepinephrine's role in human romantic love is plausible but weakly
  measured directly.
- **Three systems.** Fisher's lust / attraction / attachment framework
  organises the above: different systems, different chemistries, overlapping
  in time. It is a framework, not settled law.

Where the psychosis analogy holds and where it breaks:

| Feature | Early limerence | Psychosis | Verdict |
|---|---|---|---|
| One stimulus captures all salience | Yes, the beloved | Yes, aberrant salience | Genuine overlap |
| Intrusive, hard-to-dismiss thoughts | Common | Can occur | Partial overlap |
| Sleep/appetite disruption, arousal | Common | Common | Non-specific overlap |
| Appraisal / reality-testing | Bent, usually intact | Impaired | Difference of degree, then kind |
| Hallucinations | Not a feature | Defining feature | **Breaks** |
| Fixed delusional beliefs | Idealisation, usually correctable | Defining feature | **Breaks** |
| Disorganised thought/speech | Not a feature | Defining feature | **Breaks** |
| Course | Input-driven, decays, often becomes attachment | Can be self-sustaining, needs care | **Breaks** |

So the defensible claim is: *limerence is a temporary, salience-and-obsession
state that shares some mechanisms with psychosis-spectrum phenomena.* The
indefensible claim is: *love is a psychosis.* This repo models the first and
refuses the second.

## Run it

```bash
python examples/quickstart.py          # scenario summaries + half-lives
python simulations/run_simulations.py  # CSVs + plots in results/
python -m unittest discover tests -v   # 12 tests
```

Core model: standard library only. Plots need `matplotlib` (see
`requirements.txt`).

## How this could be tested for real

1. Experience-sampling (phone prompts, several times daily) of new lovers:
   intrusive-thought frequency, craving, sleep, appraisal tasks — fit the
   ODE per person and check whether uncertainty really multiplies intrusion.
2. Compare reciprocated vs unrequited trajectories prospectively; the model
   predicts unrequited/intermittent cases keep intrusion high far longer.
3. Test the decay prediction after breakups: craving/intrusion half-lives of
   roughly 1–2 weeks under no contact, longer with intermittent contact.
4. Beat a baseline: the ODE must out-predict a simple "time since meeting"
   curve, or it is just a story with equations.

## Limitations

- Parameters are illustrative, not fitted; variables are proxies, not
  concentrations; one person is modelled, not a couple (no feedback loop
  where each partner's state drives the other's inputs — the natural next
  version).
- Culture, attachment history, mental health, substances, and individual
  differences are absent. Real love is not only chemistry, and chemistry is
  not destiny or an excuse for harmful behaviour. Obsession that becomes
  stalking, control or threats is not "love chemistry" — it is harm.
- Nothing here is medical, diagnostic, or relationship advice.

## Repository layout

```text
love_chemistry/model.py        ODE model, scenarios, indices, half-lives
simulations/run_simulations.py CSV + plot generation
examples/quickstart.py         smallest runnable demo
tests/test_model.py            12 tests, incl. the honesty-boundary guard
docs/evidence_and_limits.md    claim-by-claim evidence and caveats
results/data, results/plots    generated outputs
```

## Selected references

- Aron, A. et al. (2005). Reward, motivation, and emotion systems associated
  with early-stage intense romantic love. *Journal of Neurophysiology*.
- Fisher, H. E., Aron, A. & Brown, L. L. (2005). Romantic love: an fMRI study
  of a neural mechanism for mate choice. *Journal of Comparative Neurology*.
- Fisher, H. E., Aron, A. & Brown, L. L. (2006). Romantic love: a mammalian
  brain system for mate choice. *Philosophical Transactions of the Royal
  Society B*.
- Marazziti, D., Akiskal, H. S., Rossi, A. & Cassano, G. B. (1999).
  Alteration of the platelet serotonin transporter in romantic love.
  *Psychological Medicine*.
- Tennov, D. (1979). *Love and Limerence: The Experience of Being in Love*.
- Kapur, S. (2003). Psychosis as a state of aberrant salience.
  *American Journal of Psychiatry*. (Source of the salience analogy — and of
  why salience alone is not the whole of psychosis.)

*Built as project "P": the human concept of love, examined with chemistry,
biology and maths — and with the honesty to say where the proof stops.*


## Documentation

- [Evidence and limits](docs/evidence_and_limits.md)
