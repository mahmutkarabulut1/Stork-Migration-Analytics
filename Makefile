.PHONY: help install data visualize model pipeline clean

# --- CONFIGURATION ---
VENV_NAME = venv
PYTHON = ./$(VENV_NAME)/bin/python
PIP = ./$(VENV_NAME)/bin/pip

.DEFAULT_GOAL := help

help:
	@echo "----------------------------------------------------------------"
	@echo "THE STORK SHIFT - FULL AUTOMATION MAKEFILE"
	@echo "----------------------------------------------------------------"
	@echo "Usage:"
	@echo "  make install   -> Creates 'venv' if missing & installs libraries"
	@echo "  make data      -> Fetch and process Climate & Human data"
	@echo "  make visualize -> Visualize historical data (Maps & Charts)"
	@echo "  make model     -> Run AI forecast models and generate reports"
	@echo "  make pipeline  -> RUN EVERYTHING (Install -> Data -> Viz -> Model)"
	@echo "  make clean     -> DELETE venv and cache files (Factory Reset)"
	@echo "----------------------------------------------------------------"

install:
	@echo "--- Checking Virtual Environment ---"
	@if [ ! -d "$(VENV_NAME)" ]; then \
		echo "venv not found. Creating new one..."; \
		python3 -m venv $(VENV_NAME); \
		echo "venv created."; \
	else \
		echo "venv already exists."; \
	fi
	@echo "--- Installing/Updating Dependencies ---"
	@$(PIP) install -r requirements.txt
	@echo "Ready to go!"

data: install
	@echo "--- Step 1: Ingesting Data ---"
	@$(PYTHON) src/data/01_fetch_climate_data.py
	@$(PYTHON) src/data/02_add_human_factor.py

visualize: install
	@echo "--- Step 2: Visualizing Trends ---"
	@$(PYTHON) src/visualization/02_visualize_history.py

model: install
	@echo "--- Step 3: AI Forecasting ---"
	@$(PYTHON) src/modeling/03_run_forecast_model.py

pipeline: data visualize model
	@echo "----------------------------------------------------------------"
	@echo "PIPELINE FINISHED SUCCESSFULLY"
	@echo "   Results are in: outputs/figures/ & outputs/reports/"
	@echo "----------------------------------------------------------------"

clean:
	@echo "--- Cleaning Project ---"
	rm -rf $(VENV_NAME)
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".ipynb_checkpoints" -exec rm -rf {} +
	@echo "All clean. Run 'make pipeline' to start fresh."
