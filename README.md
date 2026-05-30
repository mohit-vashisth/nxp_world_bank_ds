# World Bank Health Analytics Dashboard

This project analyzes World Bank health datasets to study how life expectancy, death rate, and fertility rate have changed across countries and over time.
It includes data cleaning, transformation, feature engineering, statistical analysis, visualizations, and an interactive Streamlit dashboard.
The project is built fully in Python and is designed to show both analysis skills and dashboard development skills.
It follows the assignment requirements for statistical analysis, visualizations, and dashboard creation.

## Problem Statement

The goal of this project is to study global health trends using World Bank data.
The main focus is life expectancy at birth, along with male life expectancy, female life expectancy, death rate, and fertility rate.

The project answers questions such as:
- How has life expectancy changed over time?
- How do men and women differ in life expectancy?
- Which income groups show the largest changes?
- Which countries have the strongest relationship between fertility rate and life expectancy?

## Dataset Description

This project uses the following World Bank datasets:

- Life expectancy at birth, total (years)
- Life expectancy at birth, male (years)
- Life expectancy at birth, female (years)
- Death rate, crude (per 1,000 people)
- Fertility rate, total (births per woman)

Each dataset contains country-level time series data across many years.
A metadata file is also used to add region and income group information.

## Project Architecture

The project is organized into clear stages:

- `data/raw`
  Original World Bank files, kept unchanged

- `data/processed/cleaned`
  Cleaned country-level and aggregate-level datasets

- `data/processed/transformed`
  Long-format datasets after reshaping

- `data/processed/master`
  Final merged master dataset

- `data/processed/final`
  Feature-engineered analysis-ready dataset

- `data/processed/statistics`
  Statistical result tables

- `outputs`
  Charts, maps, Sankey diagrams, and summary tables

- `dashboard`
  Streamlit app files

- `src`
  Reusable helper functions for dashboard and plotting

## Data Cleaning Pipeline

The cleaning process was done step by step:

- Standardized column names
- Converted year columns to numeric values
- Converted metric columns to float values
- Removed fully empty rows and columns
- Removed unnecessary unnamed columns
- Validated country codes
- Separated actual countries from aggregate rows
- Created country-only datasets for analysis and mapping
- Created aggregate-only datasets for macro analysis
- Reviewed missing values and kept sparse missing observations where appropriate
- Validated the cleaned datasets after transformation

## Feature Engineering

Important features were created from the cleaned master dataset:

- Gender gap in life expectancy
- Year-over-year change in life expectancy
- Year-over-year change in fertility rate
- Year-over-year change in death rate
- Life expectancy buckets for 1960 and 2023
- Country ranking features based on life expectancy
- Rolling averages for smoother trend analysis
- Normalized metrics for comparison across countries

These features make the dataset more useful for analysis, visualizations, and dashboard filters.

## Statistical Analysis

The following statistical questions were answered:

- Which income group had the largest change in the male-female life expectancy gap?
- Which income group had the largest change in variability of life expectancy?
- Which countries showed the strongest positive or negative correlation between fertility rate and life expectancy?
- Which countries showed weak or near-zero correlation?

The results were saved as summary tables in the processed data folder.

## Dashboard Features

The dashboard allows users to explore the data interactively.

Main features:
- Filter by country
- Filter by income group
- Filter by region
- Filter by year range
- KPI cards for average life expectancy, fertility rate, death rate, and gender gap
- Trend charts over time
- Country comparison charts
- Male vs female comparison charts
- Choropleth world map
- Sankey diagram for bucket transitions
- Ranking table
- CSV download option

## Key Insights

Some main insights from the project are:

- Life expectancy has generally improved over time across many countries.
- High-income countries usually have higher life expectancy than low-income countries.
- Fertility rate and life expectancy often move in opposite directions.
- Female life expectancy is generally higher than male life expectancy.
- Some countries moved significantly between low and high life expectancy buckets over time.