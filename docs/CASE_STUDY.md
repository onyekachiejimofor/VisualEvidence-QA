# Client implementation plan | Inspection and inventory data quality

## Client scenario and objective
A warehouse automation or visual inspection vendor needs consistent object labels and usable inspection images before feeding data into an AI pipeline. The pilot demonstrates a transferable QA process using 10 scientific sample images and five controlled comparison pairs; these are not actual warehouse inventory records or client data.

## Delivery workflow
1. **Intake:** inventory assets, agree taxonomy and visible-extent guidelines, check source rights and define evaluation criteria with the client.
2. **Annotation:** label each supported visible instance; record ambiguity instead of guessing hidden boundaries. Compare paired images using the agreed inspection criterion and write a concrete rationale.
3. **Automated validation:** run structural checks, screen for high-overlap same-class boxes, missing rationales and class concentration. Generate the review queue.
4. **Human review:** route OD17 to semantic adjudication, OD11 to taxonomy review, and OD18/OD19 to independent count and boundary verification. Review remaining tasks for missed or incorrect objects and criterion alignment.
5. **Release:** require reviewer sign-off, source rights clearance and an independently reviewed representative holdout. Preserve original records; version any corrections with evidence.
6. **Monitor:** track downstream errors and rework by defect category; refine guidelines when recurrent defects emerge.

## Acceptance and measurement plan

| KPI | Definition | Proposed pilot gate (not achieved result) |
|---|---|---|
| Structural validity | Valid boxes / submitted boxes | 100%; no unreviewed structural blockers |
| Required object recall | Matched reference instances / required reference instances | Client-agreed threshold using independently adjudicated labels |
| Localization IoU | Intersection / union of matched submitted and reference boxes | Class-appropriate threshold agreed before scoring |
| Preference agreement | Matching decisions / independently adjudicated comparisons | Client-agreed target, with rationale review |
| Escaped defect rate | Defects found after acceptance / audited records | Measure baseline, then improve |
| Rework cost | Review and correction hours × loaded hourly cost | Compare baseline and QA-assisted workflow |

## Illustrative business economics (not measured)
For a hypothetical 10,000-task batch, suppose 5% need correction and each correction takes 4 minutes. At $15/hour, the direct correction labor is 10,000 × 0.05 × 4/60 × $15 = $500. If an improved QA workflow reduces the escaped defect rate to 2%, the comparable correction cost is $200, a gross difference of $300 before QA implementation and review costs. These figures are illustrative assumptions, not measured results, and exclude downstream costs. Replace them with actual client data before estimating ROI.

## Deliverables and next steps
Provide normalized task records, box coordinates, rationales, structural audit outputs, review queue, release decision and change log. Expand to diverse independent scenes and appoint a second reviewer to establish reliable instance and preference references. No production use until gates are approved.
