# Practice-reference review

Comparison performed against the supplied source package after annotation export. The original reference files are not redistributed (the A/B key is marked private).

| Measure | Result | Meaning |
|---|---:|---|
| Detection example-category presence | 9/10 (90%) | The example category appears among the submitted classes; not exhaustive object/class accuracy. |
| A/B choice agreement | 5/5 (100%) | Agreement with controlled pedagogical choices; not independent model evaluation. |

The detection reference provides no ground-truth coordinates or exhaustive instance counts. Neither IoU against reference boxes, mAP, recall, nor annotation precision can be inferred. Written rationale quality has not been independently scored. The source package advises visual review and rights verification.

**Open adjudication:** OD17 is labeled Coin in the original submission; the source identifies it as Clock. Severe blur makes the visual decision ambiguous. Retain the original label, mark the case REVIEW/HOLD, and obtain a second review of the image before any approved correction. OD11 also records uncertainty about whether the rocket support base belongs inside the box. This remains an open taxonomy decision.

These comparisons are historical observations, separate from the reproducible structural audit. To independently reproduce them, obtain the original source package and compare example classes / preferences by case ID without publishing its private key.
