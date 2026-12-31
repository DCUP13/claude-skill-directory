# Step 3: Set lift-test parameters (sample size and test length)
> Based on the Reforge Growth Marketing program, Module 3: Metrics and Measurement.
## TL;DR
- Execution differs by method. Advanced models: work with the vendor or data team. Ad hoc: create, launch, count hits. **Lift tests** need enough data to represent the whole base.
- The worst outcome for a test program is that **people don't believe the results**. Plan statistical integrity *before* launch, not after.
- Start with the end in mind: compute the **sample size** for significance from four inputs (**p-value, statistical power, baseline, MDE**), then derive **test length** = total sample ÷ daily volume.
- Use an online calculator (the course recommends **Evan Miller's**). Growth marketers needn't do the math by hand, but must understand and validate it.
- Knowing the drivers lets you fit tests to constraints: raise daily spend, take a directional read, or switch methods.

## Key concepts & definitions
| Term | Definition | Common setting |
|---|---|---|
| Statistical significance | Whether the signal in the sample can be trusted enough to change strategy | — |
| P-value (tolerance) | Probability the result is a **false positive** (looks significant but isn't) | ≤ 5% (1 in 20) |
| False error rate | Probability of a **false negative** (looks non-significant but is) | ≤ 20% |
| Statistical power | 1 − false error rate | ≥ 80% |
| Baseline | The comparison outcome: the hypothesized **% incremental** of the lever | Your prior estimate; after first tests, the last measured value |
| MDE (minimum detectable effect) | How big a difference is needed for the variations to count as different. Larger MDE means fewer samples. | 5% or 10% |

Interpretation:
- P-value matters most when the result **looks important**. At 25%, there's a 1-in-4 chance it's false, so don't change strategy on it.
- Power matters most when the result **looks null**. At 50% power, "Instagram isn't incremental" is a coin flip, so don't cut the channel.
- Lower p-value plus higher power gives a more precise test (and needs more samples).

## Framework / process
1. **Pick the lever and the question** ("What % of Instagram-reported conversions are incremental?").
2. **Set the p-value** (default 0.05) and **power** (default 0.80).
3. **Set the baseline** % incremental. First test: a hypothesis (the course gives a table of common % incremental ranges by channel; ask the user for any prior estimate or vendor benchmark). Later tests: the previously measured value (e.g. a geo test showed email 60% incremental, so 60% becomes the next baseline).
4. **Set the MDE**: 5% (precise) or 10%.
5. **Get sample size per variation** from the calculator. See the formula in `templates/incrementality-program.md`, which reproduces the course numbers.
6. **Total sample** = sample per variation × 2 (control + exposed).
7. **Test length (days)** = total sample ÷ daily volume (impressions/users per day).
8. **Sanity-check against constraints.** If the length exceeds the decision deadline:
   - increase daily spend or volume;
   - accept a **directional** read at the deadline;
   - choose a different lift test with a smaller sample, or qualitative methods (surveys, interviews);
   - don't start a test you can't finish.
9. Have a data scientist run or verify the specifics where possible. The growth marketer still owns validity.

## Worked example(s)
| Case | P-value | Power | Baseline | MDE | Sample per group |
|---|---|---|---|---|---|
| Instagram, historically believed 70% incremental | 5% | 80% | 70% | 5% | **1,335** |
| B2C paid search | 5% | 80% | 80% | 5% | **1,030** |
| Worksheet: Instagram | 5% | 80% | 85% | 5% | 831 |
| Worksheet: TV | 5% | 80% | 60% | 5% | 1,514 |

**Test length (Instagram):** total samples (per-variation × 2) ÷ 50,000 impressions/day ≈ 0.1 days, so all the data comes in within one day. (The transcript's spoken figure is ~2,716 per variation; either way it's well under a day.)

**Worksheet test lengths (illustrative)**
| Channel | Sample/variation | Total | Volume/day | Test length |
|---|---|---|---|---|
| Search/SEM non-brand | 1,335 | 2,670 | 3,000 | 0.89 days |
| Instagram | 831 | 1,662 | 5,000 | 0.33 days |
| TV | 1,514 | 3,028 | 10,000 | 0.30 days |

**Constraint example:** the estimate says 11 days, but you have 7. Raise daily spend to boost impressions, or read the directional result at day 7.

## Common pitfalls
- Thinking about statistical integrity only after results arrive. By then it's too late: wasted time and money, or unusable data.
- Acting on non-significant results ("Instagram looks incremental", but the sample was too small).
- Cutting a channel on a low-power null result.
- Reusing an old baseline after the program has produced a newer measured value.
- Starting a test whose length exceeds the decision window.

## Apply it: checklist / questions to ask
- What decision will this test change, and by when? (Ask.)
- Prior % incremental for this lever? From what source? (Ask; don't invent.)
- Daily impressions or users reachable on the channel at current and possible spend? (Ask.)
- Can a data scientist verify the calculation?
- Fill "Lift Tests: Sample Size" in `templates/incrementality-program.md`: p-value, power, baseline, MDE, sample, total, volume/day, test length.
