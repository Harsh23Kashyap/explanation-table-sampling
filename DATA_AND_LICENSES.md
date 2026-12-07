# Data and licenses

## Data

- UCI Adult, https://archive.ics.uci.edu/dataset/2/adult, DOI 10.24432/C5XW20, CC BY 4.0. Files used: adult.data (32,561 rows, evaluation) and adult.test (16,281 rows, development). sha256 values are in FEASIBILITY.md. The data is not redistributed in this repository; download it from the UCI page.
- Adult is a de-identified 1994 US Census extract. It includes sex and race attributes; results here are aggregate patterns only and make no claims about individuals.

## Paper

"Explanation Tables", IEEE Data Engineering Bulletin 41(3):43-51, 2018, http://sites.computer.org/debull/A18sept/p43.pdf. Copyright IEEE. No text, figures or code from the paper are copied; the method is reimplemented from its description.

## Code

- Our code (src/, scripts/, tests/, validate/, website/): MIT, see LICENSE.
- Python dependencies, installed from PyPI and not bundled: numpy, pandas and scipy (BSD 3-Clause), scikit-learn (BSD 3-Clause), pytest (MIT). Versions are pinned in environment/uv.lock.
- Site build tools, not bundled: Vite and TypeScript (MIT).
