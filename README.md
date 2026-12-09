# Kidney Disease Classification

Authors: Carmen Zhang, Graham Greene, June Lynn, Richard von Celsing

## About

In this project we build a classification model using a logistic regression algorithm which uses patient tests and information to predict whether a patient has chronic kidney disease. In practice, if a patient is determined to likely have chronic kidney disease based on the model, a clinician can evaluate them and do further testing. On a held-out test set, our final classifier had a recall of 0.92 and an F2 score (beta = 2) of 0.88. Of the 63 patients in the test set with chronic kidney disease, the model predicted 58 of them correctly (true positives) and 5 incorrectly (false negatives), giving a recall of 0.92. The decision threshold of the model was tuned explicitly to minimize false negative predictions because they are most harmful in this context where patients with chronic kidney disease who are classified incorrectly could result in delayed treatment and avoidable adverse health outcomes. It is important to note that of the 37 healthy patients in the test set, 21 of them were flagged as having chronic kidney disease. This high false positive rate would likely not be acceptable in a clinical setting due to the incurred costs of having to run extra tests on a large number of patients who are actually healthy. Before deployment in a clinical setting, we therefore recommend improving the model's precision through further research efforts while ensuring the recall remains at a similarly high level.

The dataset used in this project contains patient lab tests, information and response labels created by L. Rubini, P. Soundarapandian, and P. Eswaran who contributed it to the UCI Machine Learning Repository in 2015. The dataset was accessed from that repository for this project and can be accessed [here](https://archive.ics.uci.edu/dataset/336/chronic+kidney+disease). Each row in the dataset corresponds to one patient and contains features related to demographics, vital signs, blood and urine tests, and medical history.

## Report

The final report is available in the following formats:
- [HTML Report](https://ubc-mds-2026-27.github.io/DSCI-522-kidney_disease_classification/)
- [PDF Report](analysis/kidney-disease-classification.pdf)

## Usage

We run the analysis in a Docker container so that everyone uses the same software and package versions. The Docker image is published on [Docker Hub](https://hub.docker.com/r/frozenjune/dsci-522-kidney_disease_classification)

To change the project (work in the container, add a package, or republish the report), see [CONTRIBUTING.md](CONTRIBUTING.md).

The `notebooks/` folder contains our earlier exploratory work from Milestone 1. The scripts in `scripts/` are the analysis of record; the notebooks are kept for reference only and are not part of the pipeline.

### Setup
If it's the first time running the project, install and launch [Docker](https://www.docker.com/get-started/), then clone this repository and move into it:

``` bash
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-kidney_disease_classification.git
cd DSCI-522-kidney_disease_classification
```

Run all commands below from the root of this repository.

### 1. Make an ssh key

If you don't have an ssh key yet, make one and press Enter at each question:

``` bash
ssh-keygen -t ed25519
```

The container lets you log in with this key. If you skip this step, Docker makes a folder named `~/.ssh/id_ed25519.pub` instead, and connecting to the container over ssh fails until you delete that folder and make the key.

### 2. Download the image

``` bash
docker compose pull
```

### 3. Run the analysis

The analysis is split into 4 scripts. They should be run in order because each script reads files written by an. earlier script. Each command is one line so they work on any terminal on Mac, Windows and Linux. The `--rm` flag makes it so the container is removed on its own once the command finished.

Download the raw data from the UCI Machine Learning Repository (internet connection needed):

```bash
docker compose run --rm analysis-env uv run python scripts/download_data.py --uci-id 336 --write-to data/raw/ckd_raw.csv
```

Next, clean and validate the data. Then, split it into train and test sets. If the validation checks fail, the script will stop with an error.

```bash
docker compose run --rm analysis-env uv run python scripts/clean_split_data.py --raw-data data/raw/ckd_raw.csv --write-to data/processed --test-size 0.25 --seed 522
```

Run the exploratory data analysis and generate the figures:

```bash
docker compose run --rm analysis-env uv run python scripts/eda.py --train data/processed/ckd_train.csv --plot-to results/figures --table-to results/tables --missing-threshold 0.1 --corr-threshold 0.7 --n-features 4
```

Fit the model pipeline on the training data and evaluate it on the test set:

```bash
docker compose run --rm analysis-env uv run python scripts/fit_evaluate_model.py --train data/processed/ckd_train.csv --test data/processed/ckd_test.csv --features results/tables/selected_features.csv --model-to results/models --plot-to results/figures --table-to results/tables --c 1 --target-recall 0.95 --seed 522
```

The scripts write files to `data/` and `results/`.

### 4. Render the report

```bash
docker compose run --rm analysis-env uv run quarto render analysis/kidney-disease-classification.qmd
```

The report shows the figures and tables from `results/`. It doesn't compute anything itself. The report is rendered to `analysis/kidney-disease-classification.html` and `analysis/kidney-disease-classification.pdf`

## Run tests
To run all unit tests inside the Docker container, use:

​```bash
docker compose run --rm analysis-env uv run python -m pytest
​```

## Dependencies

- [Docker](https://www.docker.com/)
- The image is built from the [`Dockerfile`](Dockerfile) in this repository. It installs Quarto, uv and Python with the packages listed in [`pyproject.toml`](pyproject.toml) (exact versions are locked in [`uv.lock`](uv.lock)). 

## License

This project uses two licenses:

- **Software code:** The code in this repository is licensed under the MIT License.

- **Report and written content:** The project report and other non-code written content are licensed under the Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0) License.

See [LICENSE.md](LICENSE.md) for the full license terms.

**Exceptions:**

- **Data:** The Chronic Kidney Disease data set in `data/` is not covered by the licenses above. It was created by Rubini, Soundarapandian, and Eswaran (2015), is available from the [UCI Machine Learning Repository](https://doi.org/10.24432/C5G020), and is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Code of Conduct:** [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) is adapted from the Python Software Foundation Code of Conduct and, as required by its license, is shared under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).

## AI use statement

We used AI as a learning and supporting tool rather than to complete the work for us. We asked AI to guide us step by step, explain concepts, help debug errors, and provide feedback on our code and reasoning. For example, our prompts included "Guide me step by step rather than give me the answer" and "Help me understand the error and explain how to fix it." We also asked AI to identify mistakes and suggest improvements. All final decisions, code, and written work remain the responsibility of our team.

## References

GBD Chronic Kidney Disease Collaboration. 2020. "Global, Regional, and National Burden of Chronic Kidney Disease, 1990–2017: A Systematic Analysis for the Global Burden of Disease Study 2017." *The Lancet* 395 (10225): 709–733. https://doi.org/10.1016/S0140-6736(20)30045-3.

Kovesdy, Csaba P. 2022. "Epidemiology of Chronic Kidney Disease: An Update 2022." *Kidney International Supplements* 12 (1): 7–11. https://doi.org/10.1016/j.kisu.2021.11.003.

Qin, Jiongming, Lin Chen, Yuhua Liu, Chuanjun Liu, Changhao Feng, and Bin Chen. 2020. "A Machine Learning Methodology for Diagnosing Chronic Kidney Disease." *IEEE Access* 8: 20991–21002. https://doi.org/10.1109/ACCESS.2019.2963053.

Rubini, L., P. Soundarapandian, and P. Eswaran. 2015. "Chronic Kidney Disease." UCI Machine Learning Repository. https://doi.org/10.24432/C5G020.
