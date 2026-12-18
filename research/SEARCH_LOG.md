# Search and screening log

Date: 2026-12-18 (Asia/Tokyo). Search engine results vary; this is an auditable scoping search, not a claim that every paper in every language has been found. Counts are not fabricated as a PRISMA flow diagram.

Sources searched: ACL Anthology, CVF Open Access, arXiv, official proceedings/OpenReview, AAAI, J-STAGE, publisher pages, author institutional pages and official code repositories. Secondary summaries/surveys were used only as discovery leads, not as sole evidence for detailed technical evaluation claims. The source field/locator in each record states the available evidence.

Query families actually used:

- `image humor caption generation evaluation New Yorker cartoons HOMER papers`
- `humorous image caption generation benchmark evaluation papers`
- `humorous image captioning generation CLoT`
- `cartoon caption generation evaluation 2025 2026`
- `humorous image captioning MemCap ZeroStyle CapDec`
- `stylized image captioning humorous 2024 / 2025 / 2026`
- `Content-Specific Humorous Image Captioning`
- `LoL humor generation Wang`, `Phunny caption Chen`
- `SemEval 2026 Task 1 MWAHAHA image caption evaluation official`
- `Neural Joking Machine evaluation`, `GUMI-AE`
- `Automatic Chinese Meme Generation`, `Text Location-Aware Framework Chinese Meme`
- `Dank Learning`, `Memeify`, `MemeBot`, `DeepHumor`, `MemeCraft`

Backward references were followed from HOMER, IRCoT, OxfordTVG-HIC and Warai Transformer. Later-year searches were added for HUMORCHAIN, Culture-Aware Humorous Captioning and SemEval-2026. Conference and arXiv versions of the same work are one record; NJM's journal extension is separately identified as an extension.

Inclusion: methods or benchmarks explicitly generating humorous text from a given visual stimulus; humorous-style captioning; image-conditioned meme captions; co-writing and GIF tasks tagged separately. Adjacent humor matching/ranking/explanation tasks are retained to explain evaluator calibration, not ranked as generation methods.

Exclusions/important distinctions:

- Hessel et al., Inside Jokes, BottleHumor: understanding/ranking/explanation, not a directly comparable generation endpoint.
- LoL originally dialogue; do not confuse an adapted caption baseline with the original experiment.
- PHUNNY (ACL 2025, Cocchieri et al.) is structured text puns. It is not automatically the HOMER reference called “Phunny (Chen et al., 2024)”; this citation identity needs clarification rather than guessing.
- FS-StyleCap's checked human experiment uses six styles without humorous. Moved to adjacent despite being useful interface literature.
- SentiCap, UTStyleCap4K and grounded-style work confined to sentiment are not treated as direct humor papers.
- MemeBot/text-to-meme and MemeCraft/text-to-template protocols differ from fixed-image captioning; retain the distinction.
- SemEval task reports cover many systems. The task overview is indexed; exhaustive extraction of every participating team's B1/B2 system paper is not complete. Text-only subtask A systems are outside this project's main scope.
- Control With Style, GUMI-AE, some older styled caption papers and Chinese meme papers have unresolved extraction fields. They remain `partial`; no unavailable participant counts, scores or statistical methods were invented.

Evidence status `extracted` means an evaluation section, original abstract containing the evaluation design, or official implementation evidence was checked. It does not mean all prompts, snapshots or split files have been reproduced. `partial` means the paper was located but some details remain inaccessible/unverified. `adjacent` means the task is not direct humor-caption generation.

Full PDFs/cache are local-only, excluded from Git. Short paraphrases, source URLs, extraction locations and generated CSV/Markdown/BibTeX are published. Future additions should update the structured record and rerun `scripts/export_literature.py`.
