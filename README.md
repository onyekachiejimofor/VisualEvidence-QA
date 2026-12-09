# VisualEvidence QA

[![Annotation QA](https://github.com/onyekachiejimofor/VisualEvidence-QA/actions/workflows/qa.yml/badge.svg?branch=main)](https://github.com/onyekachiejimofor/VisualEvidence-QA/actions/workflows/qa.yml)

**Computer vision data quality · Human-in-the-loop evaluation · Inspection readiness**

A reproducible visual-data QA pilot that helps inspection and inventory teams decide which annotations and image renditions are ready for further review, and which need rework before training or operational use.

> **Delivery status:** structural audit complete; production release on hold pending independent semantic review and media-rights clearance. Independent portfolio pilot, not a commissioned deployment.

## Executive results

| Detection images | Manual boxes | A/B comparisons | Structural box validity |
| :---: | :---: | :---: | :---: |
| 10 | 132 | 5 | 132/132 |

| Quality indicator | Observed result | Interpretation |
|---|---:|---|
| Manual task completion | 15/15 | All submitted tasks have manual results |
| Written reasoning | 15/15 | Traceable annotation and preference decisions |
| Same-class overlaps at IoU ≥ 0.8 | 0 | No high-overlap pairs detected by this screening rule |
| A/B practice-reference agreement | 5/5 | Controlled preference comparisons, not model benchmarking |
| Detection example-category presence | 9/10 | Reference category check, not exhaustive accuracy |
| Dense-scene concentration | 119/132 (90.2%) | Expand independent scenes before generalizing |

## The business problem

A visual inspection or inventory platform can suffer from miscounts, unreliable training labels and low-quality inspection imagery. A structurally invalid bounding box is cheap to detect automatically, but a geometrically valid box can still have the wrong class or omit an object. A sharp-looking image may also omit the context needed to make a business decision. Sending these cases straight into a training or inspection workflow risks rework and unreliable results.

**Solution:** a two-track annotation workflow with a reproducible structural audit, a prioritized task-level review queue and an explicit release gate. Human reviewers remain responsible for semantic correctness.

```mermaid
flowchart LR
    A[Visual evidence] --> B[Object localization]
    A --> C[Criterion-driven image comparison]
    B --> D[Structural QA]
    C --> D
    D --> E[Prioritized review queue]
    E --> F[Independent semantic review]
    F --> G[Release gate]
```

## Selected annotation evidence

### 01 / Multi-class localization — OD13

![Motorcycle and box annotation in Label Studio](evidence/01-multiclass-detection.png)

One vehicle and four boxes were annotated. This tests separation of supported object classes and exclusion of unrelated background objects, a relevant capability for visual asset and inventory workflows. See [original normalized records](data/annotations.json) for exact coordinates and reasoning.

### 02 / Dense instance counting — OD18 and OD19

![Coin instance annotation in Label Studio](evidence/02-instance-counting.png)

24 coin instances were submitted in a single image. Closely spaced objects require instance separation; a count error can propagate into downstream inventory records.

![Brick instance annotation in Label Studio](evidence/03-dense-localization.png)

95 brick instances were submitted in a single image. This demonstrates work on repetitive, densely packed objects. Both counts still require independent verification; their concentration is a dataset diversity risk.

### 03 / Image suitability for inspection — AB02 and AB03

![Warehouse low-light comparison and rationale](evidence/04-low-light-preference.png)

**AB02 — B preferred.** Better shadow detail supports inspection of the forklift, workers and stacked boxes. The operational criterion is usable evidence, not aesthetic preference.

![Commercial kitchen framing comparison and rationale](evidence/05-context-preference.png)

**AB03 — A preferred.** Wider framing retains more workspace context. An image can look clear while omitting information needed to inspect the scene. The remaining comparisons cover blur, compression and highlight loss; all five choices and rationales are in [preferences.csv](reports/preferences.csv).

### 04 / Exception handling — OD17

![Ambiguous blurred object annotation and reasoning](evidence/06-ambiguity-review.png)

The original submission identifies a blurred circular object as Coin; source category guidance identifies Clock. This is held for adjudication, not silently corrected. OD11 also requires a decision on whether the support base belongs in the rocket box. See the [adjudication register](docs/ADJUDICATION.md).

## From annotations to an operational decision

The audit generates a structured inventory of boxes, image preferences and quality issues. The additional release-gate tool turns those findings into a task-level queue, routing semantic conflicts and structural failures ahead of ordinary review. A task that passes structural checks is **not** automatically approved for model training.

| Client requirement | Deliverable | Acceptance condition |
|---|---|---|
| Traceable object records | [boxes.csv](reports/boxes.csv) | Valid dimensions and class labels; independent visible-extent review |
| Useful inspection images | [preferences.csv](reports/preferences.csv) | One preference and evidence-specific rationale; criterion review |
| Prioritized rework | [review_queue.csv](reports/review_queue.csv) | Conflicts and structural defects routed to review |
| Release governance | [release_gate.json](reports/release_gate.json) | Semantic sign-off, coverage and rights verified before production release |
| Repeatable QA | [audit.py](src/audit.py), [release_gate.py](src/release_gate.py) | Automated tests and repeatable reports |

## Run the project

Python 3.10+; no external packages required. From the repository root:

```bash
python src/audit.py
python src/release_gate.py
python -m unittest discover -s tests -v
```

The tests include intentionally corrupted copies of annotations to demonstrate detection of invalid geometry, duplicate task IDs and missing preference rationale. These fixtures are **not** errors observed in the original submissions.

## Business implementation and success measures

See [client implementation plan](docs/CASE_STUDY.md) for a pilot-to-production workflow, acceptance criteria, measurable KPIs and an illustrative rework-cost model. See [reference assessment](reports/reference_review.md) for the limits of the practice reference scores.

## Repository map

| Directory | Purpose |
|---|---|
| `data/` | Normalized manual annotation records, original decisions preserved |
| `src/` | Standard-library Python QA and release routing |
| `tests/` | Regression and deliberately injected defect checks |
| `reports/` | Reproducible CSV/JSON outputs and reference review |
| `docs/` | Business implementation, adjudication and publication guidance |
| `evidence/` | Six selected, account-redacted screenshots |

## Provenance, limitations and contributions

Detection images are real-source scientific sample photos; preference pairs are controlled transformations of AI-generated photo-style base images, not outputs of competing models. Original media binaries and private answer keys are excluded. The source package requires source-specific rights verification; screenshots contain those images and must be cleared before public redistribution. See [publication checklist](docs/PUBLISH_CHECKLIST.md) and [evidence notes](evidence/README.md).

The sample is small and skewed toward two dense images. No independently adjudicated reference boxes, exhaustive instance counts, production model metrics or realized client savings are available. Structural validity is not localization accuracy. Original manual annotations and rationales are the portfolio owner's work; repository organization, documentation and Python tooling were prepared with AI assistance.
