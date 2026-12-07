# Paper selection

Speed-first scope: 2 candidates checked, the first that passes the feasibility gate is chosen. Checked 2026-12-02.

## Candidate 1: Explanation Tables

- Venue and year: IEEE Data Engineering Bulletin 41(3):43-51, 2018
- Authors and affiliations as printed: Kareem El Gebaly (University of Waterloo), Guoyao Feng (CMU), Lukasz Golab (University of Waterloo), Flip Korn (Google Research), Divesh Srivastava (AT&T Labs - Research). Golab is third of 5 authors; the paper is listed on his own publication page under "Bringing order to data".
- Open-access URL: http://sites.computer.org/debull/A18sept/p43.pdf (9 pages)
- Code: the paper releases no code and links none for explanation tables. No PyPI package found under "explanation-tables" or "explanationtables" (HTTP 404, 2 of 2 names). The Flashlight algorithm is fully specified in Section 2 with a worked example (Tables 1 to 5), so it can be reimplemented from the paper in pandas and NumPy. Copyright: IEEE, personal use permitted; no text or code is copied.
- Data: Adult (UCI Machine Learning Repository, DOI 10.24432/C5XW20), license CC BY 4.0 per the dataset page. The second dataset, Upgrade (airline tickets from diditclear.com), is not available as a public file and is out of scope.
- Ethics check: Adult is a public, de-identified 1994 US Census extract with no names or identifiers; it contains sex and race attributes, so any write-up reports aggregate patterns only and makes no claims about individuals.
- Feasibility gate:
  - Authorship: pass (author list and his page).
  - Access: pass (open PDF).
  - Artifact: partial. No author code; reimplementation from the paper with pip packages (pandas, NumPy, scikit-learn for the decision tree baseline).
  - Data: pass for Adult (32,561 rows, 8 categorical attributes per the paper).
  - Compute fit: pass. The paper reports 252 seconds for 50 patterns on Adult on a 3.3 GHz AMD machine with sample size 16. A vectorized Python version is estimated at under 15 minutes per run, conservatively; the reduced run uses k = 20 patterns where needed.
  - Scale: the effect (explanation tables above decision trees in average information gain on Adult, Figure 1 right) shows across the whole 1 to 50 pattern range, so a 20-pattern run still tests it.
- Substance scores: scientific value 22/30, centrality 20/25 (his explanation and data summarization line), headroom 14/20 (the SURPRISE crossover below 8 patterns and the effect of sample size are open), scale invariance 13/15, application and fit 8/10. Total 77/100.

## Candidate 2: RAGE Against the Machine: Retrieval-Augmented LLM Explanations

- Venue and year: ICDE 2024, demo paper, 5469-5472; tech report arXiv 2405.13000
- Authors: Joel Rorseth, Parke Godfrey, Lukasz Golab, Divesh Srivastava, Jaroslaw Szlichta (arXiv author list and his page).
- Code: no repository link on the arXiv abstract page.
- Feasibility gate: fail on compute fit. Counterfactual explanations need many LLM calls per question (one per pruned context subset), which is local LLM generation at the scale the card rules out. Not scored further.

## Chosen paper

Chosen paper: Explanation Tables (El Gebaly, Feng, Golab, Korn, Srivastava, IEEE Data Engineering Bulletin 2018). It is the first of 2 candidates to pass the gate. The reproduced result is Figure 1 (right): average information gain against number of patterns on Adult, explanation tables (Flashlight, sample size 16, averaged over 5 runs) against scikit-learn decision trees. Caveat carried forward: there is no author code, so every result will be a separately implemented local reimplementation, labelled as such.
