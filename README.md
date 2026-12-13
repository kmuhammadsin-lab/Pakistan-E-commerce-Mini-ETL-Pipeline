# Pakistan E-commerce – Mini ETL Pipeline

**Author:** Muhammad Sinan

## Project Overview

This project implements a Mini ETL Pipeline using Python and Pandas on Pakistan's Largest E-commerce Dataset.

The project extracts raw e-commerce data, cleans and transforms it, saves processed results into CSV and JSON files, and performs exploratory data analysis.

## Dataset

**Dataset Name:** Pakistan's Largest E-commerce Dataset

**Source:** Kaggle

**Dataset Link:** https://www.kaggle.com/datasets/zusmani/pakistan-largest-ecommerce-dataset

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Jupyter Notebook

## Data Cleaning Operations

1. Removed empty columns.
2. Removed duplicate records.
3. Cleaned text columns.
4. Converted date columns into datetime format.
5. Converted numeric columns into appropriate data types.
6. Handled missing values.
7. Removed invalid prices and quantities.
8. Created new analytical columns.

## Analysis Questions

1. Which product category generates the highest revenue?
2. Which payment method is most popular?
3. Which month generates the highest revenue?
4. What is the most common order status?
5. Which product categories have the highest average prices?

## Top Findings

The project identifies:

- Highest-revenue product categories.
- Most popular payment methods.
- Monthly revenue trends.
- Distribution of order statuses.
- Average product prices across categories.

Actual findings are generated automatically when the notebook runs.

## Output Files

- cleaned_data.csv
- category_analysis.csv
- monthly_sales.csv
- payment_analysis.csv
- final_results.json

## How to Run

Install dependencies:

```bash
pip install pandas numpy matplotlib jupyter
```

Open Jupyter Notebook:

```bash
jupyter notebook
```

Open `etl_analysis.ipynb` and run all cells.

## Project Goal

The goal is to understand the ETL process, practice real-world data cleaning, perform data analysis, and develop practical data engineering skills.
