# Third-party notices

- Unslop by Damir Sokolovsky (https://heydamir.design/unslop), CC BY 4.0, commit 620163e. Its signs list and passes guided the site design review in website/UNSLOP_REVIEW.md. No Unslop code or text is copied into the site.
- Adult data set, UCI Machine Learning Repository, CC BY 4.0. Read at build time to decode pattern values and count matching rows; the data file is not bundled with the site.
- Vite and TypeScript (MIT), used as build tools for website/; they are not shipped in the built pages beyond Vite's own module loader.
- numpy, pandas, scipy and scikit-learn (BSD 3-Clause) and pytest (MIT), installed from PyPI through environment/uv.lock; none of their code is copied into this repository.
