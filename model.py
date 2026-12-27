"""A dimensionless dynamical-systems model of romantic love.

IMPORTANT SCOPE
---------------
This module does NOT prove that love is psychosis, and it does not diagnose
anyone.  It formalises a narrower, testable analogy:

    Early romantic attraction can temporarily raise reward salience,
    arousal, intrusive preoccupation and stress while lowering calm
    appraisal.  Those four features overlap *partly* with features
    discussed in psychosis research (especially aberrant salience), but
    the defining clinical phenomena of psychosis -- hallucinations,
    delusions and disorganised thought/speech -- are not modelled here
    and are not implied by a high score in this toy system.

All state variables are normalised proxies in roughly [0, 1].  They are
not blood concentrations, receptor densities, or brain measurements.
Time is in days.  The core model uses only the Python standard library.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Callable, Dict, Iterable, List, Sequence, Tuple

State = Tuple[float, float, float, float, float, float, float]
# state order: reward, arousal, intrusion, attachment, stress, appraisal, familiarity
STATE_NAMES = (
    "reward",
    "arousal",
    "intrusion",
    "attachment",
    "stress",
    "appraisal",
    "familiarity",
)

BASELINE_STATE: State = (0.12, 0.15, 0.05, 0.10, 0.15, 0.85, 0.0)
ELEVATED_STATE: State = (0.90, 0.80, 0.85, 0.45, 0.70, 0.45, 0.50)


def _clip(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return min(hi, max(lo, x))


def sigmoid(x: float) -> float:
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    z = math.exp(x)
    return z / (1.0 + z)


@dataclass(frozen=True)
class Inputs:
    """External/social inputs at one moment, each nominally in [0, 1].

    contact:     rewarding contact / signals from the beloved
    uncertainty: not knowing whether feelings are returned
    intimacy:    shared care, trust, touch, self-disclosure, reliability
    separation:  rejection, loss, or enforced absence
    support:     sleep, friends, routine, perspective, self-regulation
    """

    contact: float = 0.0
    uncertainty: float = 0.0
    intimacy: float = 0.0
    separation: float = 0.0
    support: float = 0.5

    def validated(self) -> "Inputs":
        for name in ("contact", "uncertainty", "intimacy", "separation", "support"):
            value = getattr(self, name)
            if not math.isfinite(value) or not (0.0 <= value <= 1.0):
                raise ValueError(f"{name} must be finite and in [0, 1], got {value!r}")
        return self


@dataclass(frozen=True)
class Params:
    """Rates are per day.  Decay terms are what make the state temporary."""

    # Baselines the system returns toward when inputs are removed.
    reward0: float = 0.12
    arousal0: float = 0.15
    attachment0: float = 0.10
    stress0: float = 0.15
    appraisal0: float = 0.85

    # Relaxation / decay rates (1/day).
    k_reward: float = 0.075
    k_arousal: float = 0.25
    k_intrusion: float = 0.055
    k_attachment: float = 0.014
    k_stress: float = 0.18
    k_appraisal: float = 0.060
    k_familiarity: float = 0.030
    k_forgetting: float = 0.006

    # Production / coupling strengths.
    a_reward: float = 0.22
    a_arousal: float = 0.30
    a_intrusion: float = 0.16
    a_attachment: float = 0.035
    a_stress: float = 0.22
    a_appraisal_suppression: float = 0.12
    a_separation_craving: float = 0.10


DEFAULT_PARAMS = Params()
InputFn = Callable[[float], Inputs]


def half_lives(params: Params = DEFAULT_PARAMS) -> Dict[str, float]:
    """Half-life in days of each linear relaxation term: t_half = ln(2)/k."""
    rates = {
        "reward": params.k_reward,
        "arousal": params.k_arousal,
        "intrusion": params.k_intrusion,
        "attachment": params.k_attachment,
        "stress": params.k_stress,
        "appraisal_recovery": params.k_appraisal,
    }
    return {name: math.log(2.0) / rate for name, rate in rates.items()}


def derivatives(
    state: Sequence[float],
    t: float,
    input_fn: InputFn,
    params: Params = DEFAULT_PARAMS,
) -> State:
    """Right-hand side of the ODE system.

    Chemistry/biology mapping (analogy, not measurement):
      reward     ~ dopamine-linked wanting / incentive salience
      arousal    ~ norepinephrine/adrenaline-linked activation
      intrusion  ~ obsessive preoccupation (sometimes discussed alongside
                   serotonergic findings; the evidence is mixed)
      attachment ~ oxytocin/vasopressin-linked bonding and calm affiliation
      stress     ~ cortisol/HPA-axis-linked strain
      appraisal  ~ prefrontal reality-testing, perspective and inhibition
      familiarity~ habituation: novelty falls as contact becomes predictable
    """
    if len(state) != 7:
        raise ValueError("state must have 7 components")
    reward, arousal, intrusion, attachment, stress, appraisal, familiarity = state
    u = input_fn(t).validated()
    p = params

    # Novelty is high at first and falls with familiarity.  Uncertainty
    # amplifies reward drive in the model: intermittent, unpredictable
    # signals are harder to habituate to than steady ones.
    novelty = u.contact * (1.0 - 0.55 * familiarity / (0.35 + familiarity))
    reward_drive = novelty * (0.65 + 0.55 * u.uncertainty)
    # After a bond exists, separation can itself produce craving.
    reward_drive += 1.4 * p.a_separation_craving / 0.10 * u.separation * attachment

    d_reward = -p.k_reward * (reward - p.reward0) + p.a_reward * reward_drive * (1.0 - reward)
    d_arousal = (
        -p.k_arousal * (arousal - p.arousal0)
        + p.a_arousal * (0.7 * u.contact + 0.6 * u.uncertainty * reward) * (1.0 - arousal)
    )
    # Intrusion needs both salience and uncertainty (or loss of an
    # attachment figure).  Secure reciprocity starves this term.
    intrusion_drive = reward * u.uncertainty + 0.8 * u.separation * attachment
    d_intrusion = -p.k_intrusion * intrusion + p.a_intrusion * intrusion_drive * (1.0 - intrusion)

    d_attachment = (
        -p.k_attachment * (attachment - p.attachment0)
        + p.a_attachment * u.intimacy * (0.35 + 0.65 * u.contact) * (1.0 - attachment)
        - 0.010 * u.separation * attachment
    )
    stress_drive = u.uncertainty * reward + u.separation * (0.35 + attachment)
    d_stress = -p.k_stress * (stress - p.stress0) + p.a_stress * stress_drive * (1.0 - stress)

    # Appraisal recovers toward baseline, faster with support/sleep, and is
    # temporarily suppressed when reward salience is far above baseline.
    recovery = p.k_appraisal * (0.65 + 0.70 * u.support + 0.90 * attachment)
    suppression = p.a_appraisal_suppression * max(0.0, reward - 0.35) * appraisal
    suppression += 0.020 * max(0.0, intrusion - 0.55) * appraisal
    d_appraisal = recovery * (p.appraisal0 - appraisal) - suppression

    d_familiarity = p.k_familiarity * u.contact * (1.0 - familiarity) - p.k_forgetting * familiarity

    return (
        d_reward,
        d_arousal,
        d_intrusion,
        d_attachment,
        d_stress,
        d_appraisal,
        d_familiarity,
    )


def rk4_step(
    state: State,
    t: float,
    dt: float,
    input_fn: InputFn,
    params: Params = DEFAULT_PARAMS,
) -> State:
    if dt <= 0:
        raise ValueError("dt must be positive")

    def add(s: Sequence[float], d: Sequence[float], scale: float) -> State:
        return tuple(s[i] + scale * d[i] for i in range(7))  # type: ignore[return-value]

    k1 = derivatives(state, t, input_fn, params)
    k2 = derivatives(add(state, k1, dt / 2.0), t + dt / 2.0, input_fn, params)
    k3 = derivatives(add(state, k2, dt / 2.0), t + dt / 2.0, input_fn, params)
    k4 = derivatives(add(state, k3, dt), t + dt, input_fn, params)
    nxt = tuple(
        state[i] + dt * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]) / 6.0
        for i in range(7)
    )
    # Safety clip only; with default parameters trajectories stay inside
    # these bounds without relying on the clip.
    return tuple(_clip(x, 0.0, 1.15) for x in nxt)  # type: ignore[return-value]


def derived_indices(state: Sequence[float]) -> Dict[str, float]:
    """Readable indices in [0, 1] derived from the state.

    ``psychosis_like_overlap`` is deliberately *not* called a psychosis
    score.  It averages four non-specific features (salience, intrusion,
    appraisal dip, arousal).  It contains no hallucination, delusion, or
    disorganisation term, so it cannot diagnose or prove psychosis.
    """
    reward, arousal, intrusion, attachment, stress, appraisal, _ = state
    limerence = sigmoid(
        3.2 * reward + 2.3 * intrusion + 1.3 * arousal + 0.9 * stress
        - 2.4 * appraisal - 2.3
    )
    overlap = _clip(
        0.30 * reward + 0.30 * intrusion + 0.20 * (1.0 - appraisal) + 0.20 * arousal
    )
    return {
        "limerence": limerence,
        "attachment_index": _clip(attachment * (0.55 + 0.45 * appraisal)),
        "euphoria_proxy": _clip(reward * (1.0 - 0.40 * stress)),
        "craving": _clip(reward * (0.40 + 0.60 * intrusion)),
        "psychosis_like_overlap": overlap,
        "reality_testing": _clip(appraisal),
        # A derived inverse proxy for discussion only -- not serotonin.
        "serotonin_proxy_inverse_of_intrusion": _clip(1.0 - 0.55 * intrusion),
        "sleep_disruption_proxy": _clip(0.50 * arousal + 0.30 * intrusion + 0.20 * stress),
    }


@dataclass
class Trajectory:
    times: List[float]
    states: List[State]
    indices: List[Dict[str, float]]

    def column(self, name: str) -> List[float]:
        if name in STATE_NAMES:
            i = STATE_NAMES.index(name)
            return [s[i] for s in self.states]
        return [row[name] for row in self.indices]

    def at(self, day: float) -> Tuple[State, Dict[str, float]]:
        """Nearest sampled state/index pair to ``day``."""
        i = min(range(len(self.times)), key=lambda j: abs(self.times[j] - day))
        return self.states[i], self.indices[i]

    def peak(self, name: str) -> Tuple[float, float]:
        values = self.column(name)
        i = max(range(len(values)), key=lambda j: values[j])
        return self.times[i], values[i]

    def mean_between(self, name: str, start: float, end: float) -> float:
        values = [v for t, v in zip(self.times, self.column(name)) if start <= t <= end]
        if not values:
            raise ValueError("empty time window")
        return sum(values) / len(values)


def simulate(
    input_fn: InputFn,
    days: float = 180.0,
    dt: float = 0.25,
    initial: State = BASELINE_STATE,
    params: Params = DEFAULT_PARAMS,
) -> Trajectory:
    if days <= 0 or dt <= 0:
        raise ValueError("days and dt must be positive")
    steps = int(round(days / dt))
    state = initial
    times: List[float] = []
    states: List[State] = []
    indices: List[Dict[str, float]] = []
    for step in range(steps + 1):
        t = step * dt
        times.append(t)
        states.append(state)
        indices.append(derived_indices(state))
        if step < steps:
            state = rk4_step(state, t, dt, input_fn, params)
    return Trajectory(times, states, indices)


# ---------------------------------------------------------------------------
# Scenarios: social input patterns, not personality types or diagnoses.
# ---------------------------------------------------------------------------

def _ramp(t: float, start: float, end: float, lo: float, hi: float) -> float:
    if t <= start:
        return lo
    if t >= end:
        return hi
    x = (t - start) / (end - start)
    smooth = x * x * (3.0 - 2.0 * x)
    return lo + (hi - lo) * smooth


def baseline_inputs(t: float) -> Inputs:
    return Inputs(support=0.6)


def reciprocated_inputs(t: float) -> Inputs:
    """Mutual, increasingly secure contact."""
    return Inputs(
        contact=_ramp(t, 0, 14, 0.0, 0.85),
        uncertainty=_ramp(t, 0, 60, 0.70, 0.15),
        intimacy=_ramp(t, 15, 90, 0.05, 0.85),
        support=0.65,
    )


def intermittent_inputs(t: float) -> Inputs:
    """Hot-and-cold signals: brief contact, long ambiguity."""
    contact = 0.95 if (t % 7.0) < 3.0 else 0.05
    if t < 3.0:
        contact = _ramp(t, 0, 3, 0.0, 0.95)
    return Inputs(
        contact=contact,
        uncertainty=0.88,
        intimacy=0.22,
        support=0.35,
    )


def rejection_inputs(t: float) -> Inputs:
    """Reciprocated bond, then separation at day 75."""
    if t < 75.0:
        return reciprocated_inputs(t)
    separation = math.exp(-(t - 75.0) / 18.0)
    return Inputs(
        contact=0.0,
        uncertainty=_ramp(t, 75, 130, 0.65, 0.20),
        intimacy=0.0,
        separation=_clip(separation),
        support=0.55,
    )


def secure_long_term_inputs(t: float) -> Inputs:
    return Inputs(contact=0.65, uncertainty=0.08, intimacy=0.92, support=0.80)


def no_contact_inputs(t: float) -> Inputs:
    return Inputs(support=0.70)


SCENARIOS: Dict[str, Tuple[InputFn, State, float]] = {
    "baseline": (baseline_inputs, BASELINE_STATE, 180.0),
    "reciprocated": (reciprocated_inputs, BASELINE_STATE, 240.0),
    "intermittent_uncertain": (intermittent_inputs, BASELINE_STATE, 240.0),
    "rejection_after_bond": (rejection_inputs, BASELINE_STATE, 300.0),
    "secure_long_term": (secure_long_term_inputs, BASELINE_STATE, 365.0),
    "no_contact_decay": (no_contact_inputs, ELEVATED_STATE, 180.0),
}


def run_scenario(name: str, dt: float = 0.25) -> Trajectory:
    if name not in SCENARIOS:
        raise KeyError(f"unknown scenario {name!r}; choose from {sorted(SCENARIOS)}")
    input_fn, initial, days = SCENARIOS[name]
    return simulate(input_fn, days=days, dt=dt, initial=initial)


def summarise(name: str, traj: Trajectory) -> Dict[str, float | str]:
    """Compact, honest summary numbers for README/tables."""
    _, final = traj.at(traj.times[-1])
    return {
        "scenario": name,
        "days": traj.times[-1],
        "peak_reward": traj.peak("reward")[1],
        "peak_intrusion": traj.peak("intrusion")[1],
        "peak_overlap": traj.peak("psychosis_like_overlap")[1],
        "peak_limerence": traj.peak("limerence")[1],
        "final_attachment": traj.column("attachment")[-1],
        "final_appraisal": traj.column("appraisal")[-1],
        "final_overlap": final["psychosis_like_overlap"],
        "final_limerence": final["limerence"],
    }
