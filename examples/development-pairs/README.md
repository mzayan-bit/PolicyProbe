# Three draft development policy pairs

Authored December 4, 2026 after the small target-suitability experiment. These 30 cases are development material, not held-out evaluation data or the final 30-pair benchmark. Do not claim generalization from them.

| Pair | Changed mechanism | Cases |
| --- | --- | ---: |
| grandfathered-returns | Purchase-date grandfathering with a shorter return window | 10 |
| cancellation-refunds | Unused annual subscriptions become refund-eligible during a grace period | 10 |
| booking-fee-waiver | Advance notice plus unchanged route creates a fee exemption | 10 |

Each pair includes changed outcomes, preserved outcomes and a relevant missing-fact question. Inclusive boundaries and irrelevant missing facts are explicit in the prose. Dates and numeric inputs are fictional. Fees are unitless. The cases assume returnable items, active subscriptions and available booking modifications; they do not model inventories, taxes, payment failures or real customer information.

Top-level JSON contains only policy text and candidate facts. Expected actions, state and groups live separately in `oracles/`. This is an architectural separation, not access control; future selectors must receive only the top-level inputs. Each expected clarification names the missing field and must occur before action. Refund booleans refer to a full refund; booking fees are numeric units.

Labels were authored as explicit expected outcomes. A separate rule implementation in tests/test_development_pairs.py checks their arithmetic and boundaries without reading policy prose. All labels agree with that check. Both were authored in the same solo workflow, so shared interpretation errors remain possible. There has been no independent human review. Do not describe these as validated ground truth for a paper.

Next gates: review prose and labels in a blinded second pass, log disagreements, implement isolated subscription/booking state adapters and a target wrapper supporting their action vocabulary, and execute the paired development pilot. The current premium-return CLI does not load these JSON files. Keep these entire policy families out of any eventual held-out split if they inform tuning.
