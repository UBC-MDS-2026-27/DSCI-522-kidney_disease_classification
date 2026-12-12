# Makefile for Kidney Disease Classification
#
# Run it inside the container, from the root of this repository:
#     docker compose run --rm analysis-env make all
# Each rule names the file it makes (the target), the files it needs
# (the input data, the script and the functions in src/ that the script uses),
# and the command that makes it. Make only reruns a command when the target
# is missing, or older than one of the files it needs.
# The commands start with `uv run`, because the container's Dockerfile doesn't
# put the uv environment (/opt/venv) first on the PATH.

# Targes are names for groups of steps, not files
.PHONY : all clean publish

# Run the whole analysis, render the report and publish it to docs/
# a plain "make" command will run this too since it is the first target
all : publish

# 1. Download the raw data from the UCI Machine learning Repository and save it to data/raw
data/raw/ckd_raw.csv : scripts/download_data.py src/combine_features_target.py
	uv run python scripts/download_data.py --uci-id 336 --write-to data/raw/ckd_raw.csv

# 2. Clean, validate the raw data and split it into train and test sets
data/processed/ckd_train.csv data/processed/ckd_test.csv : \
scripts/clean_split_data.py src/strip_whitespace.py \
data/raw/ckd_raw.csv
	uv run python scripts/clean_split_data.py --raw-data data/raw/ckd_raw.csv \
	--write-to data/processed --test-size 0.25 --seed 522

# 3. Run the exploratory data analysis and generate the figures
results/figures/feature_correlation_heatmap.png results/figures/missing_values.png results/tables/feature_target_correlation.csv \
results/tables/selected_features.csv : \
scripts/eda.py src/select_features.py \
data/processed/ckd_train.csv
	uv run python scripts/eda.py --train data/processed/ckd_train.csv --plot-to results/figures \
	--table-to results/tables --missing-threshold 0.1 --corr-threshold 0.7 --n-features 4

# 4. Fit model pipeline on training set and evaluate it on test set
# Saves the fitted model, and tables and figures for model evaluation
results/models/ckd_final_model.pickle results/figures/cv_f2_scores.png results/figures/confusion_matrix.png \
results/figures/precision_recall_curve.png results/tables/small_c_check.csv results/tables/confusion_matrix_counts.csv \
results/tables/decision_threshold.csv results/tables/test_scores.csv : scripts/fit_evaluate_model.py \
src/build_model_pipeline.py \
data/processed/ckd_train.csv \
data/processed/ckd_test.csv \
results/tables/selected_features.csv
	uv run python scripts/fit_evaluate_model.py --train data/processed/ckd_train.csv --test \
	data/processed/ckd_test.csv --features results/tables/selected_features.csv --model-to results/models --plot-to results/figures \
	--table-to results/tables --c 1 --target-recall 0.95 --seed 522

# 5. Render the report to HTML and PDF
# It depends on all files it reads: its source, references, Quarto settings
# figures, tables and data
analysis/kidney-disease-classification.html analysis/kidney-disease-classification.pdf : analysis/kidney-disease-classification.qmd \
references.bib \
_quarto.yml \
data/raw/ckd_raw.csv \
data/processed/ckd_train.csv \
data/processed/ckd_test.csv \
results/tables/test_scores.csv \
results/tables/confusion_matrix_counts.csv \
results/tables/feature_target_correlation.csv \
results/tables/decision_threshold.csv  \
results/tables/small_c_check.csv \
results/tables/feature_target_correlation.csv \
results/figures/missing_values.png \
results/figures/confusion_matrix.png \
results/figures/cv_f2_scores.png \
results/figures/precision_recall_curve.png \
results/figures/feature_correlation_heatmap.png
	uv run quarto render analysis/kidney-disease-classification.qmd

# 6. Publish the report on Github Pages, which serves the docs/ folder:
# copy the rendered report to docs/index.html, and the PDF next to it.
# The .nojekyll file tells GitHub Pages to serve the files as they are.
# Commit and push docs/ after this runs.
publish : docs/index.html docs/kidney-disease-classification.pdf

docs/index.html : analysis/kidney-disease-classification.html
	mkdir -p docs
	cp analysis/kidney-disease-classification.html docs/index.html
	touch docs/.nojekyll

docs/kidney-disease-classification.pdf : analysis/kidney-disease-classification.pdf
	mkdir -p docs
	cp analysis/kidney-disease-classification.pdf docs/kidney-disease-classification.pdf

# Delete everything the Make pipeline so "make all" starts from scratch
# Keeps docs/ since Github Pages serves published report from it
clean :
	rm -rf data/raw data/processed
	rm -rf results
	rm -rf analysis/kidney-disease-classification.html
	rm -rf analysis/kidney-disease-classification.pdf
