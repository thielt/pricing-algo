# Pricing Algorithm
## Overview 
The Pricing Algorithm is a tool that analyzes and predicts distributions of data, specifically for price-related data such as ticket prices, demand patterns, or any other variable that can be modeled with a probability distribution. This project automatically determines whether the data follows a discrete or continuous distribution and applies statistical models (such as Normal, Exponential, Gamma, Log-Normal, and Poisson) to generate predictions based on historical data.

The system is designed to handle a mix of data types (numeric and string), process large datasets, and provide useful predictions that can be integrated into various applications, such as pricing models, demand forecasting, or decision-making systems.

## Features
### Data Loading: Import data from a JSON file containing mixed data types (e.g., integers, floats, strings) and convert it into a consistent format for analysis.
### Data Classification: Automatically determines whether the data for each column is best modeled as a discrete or continuous distribution.
### Distribution Analysis:
- Normal Distribution: Fits data to a normal distribution and generates predictions based on the mean and standard deviation.
- Exponential Distribution: Applies the exponential distribution model to predict event occurrences over time.
- Gamma Distribution: Uses the shape and scale parameters to fit and predict data using a Gamma distribution.
- Log-Normal Distribution: Assumes the data follows a log-normal distribution and generates predictions based on the log of the data.
- Poisson Distribution: Applies the Poisson distribution for discrete count-based data (e.g., counts of tickets or events).
  
Flexibility: Handles mixed data types (numeric and string) and can process both discrete and continuous data.
