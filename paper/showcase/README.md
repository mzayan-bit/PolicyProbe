# Data Showcase working paper

[Three-page IEEE-format draft](policyprobe.pdf) · [LaTeX source](main.tex) · [Submission checklist](../submission-checklist.md)

The current manuscript focuses on the reusable mixed-structure data. The earlier [development manuscript](../draft.md) preserves the broader rule-screening studies. These documents describe overlapping work.

From the repository root, compile with Tectonic and the IEEEtran conference class.

```sh
tectonic -o paper/showcase paper/showcase/main.tex
```

The build produces `paper/showcase/main.pdf`. The reviewed copy is named `policyprobe.pdf`. The TeX installation may download fonts on first use. To check evidence without building the paper, run `python3 -I -B scripts/verify_evidence.py`.

## Before submission

The PDF deliberately leaves author details unconfirmed. Verify names, affiliation, contact information, contributions, citations and the AI disclosure. Resolve code and data licensing separately. Obtain a versioned archive identifier or explain its absence, then update the artifact statement. No signed authorship declaration, licensing grant or submission is included.
