import os
import pandas as pd
import json
import matplotlib.pyplot as plt
import seaborn as sns

# Function to load and merge data (as per the previous implementation)
def load_and_merge_data(year):
    # Load weather data for the given year
    with open(f'data/{year}_weather.json', 'r') as file:
        weather_data = json.load(file)
    
    # Load bookings data
    with open('data/bookings.json', 'r') as file:
        bookings_data = json.load(file)
    
    # Convert JSON data to DataFrames
    weather_df = pd.DataFrame(weather_data)
    bookings_df = pd.DataFrame(bookings_data)
    
    # Ensure required columns exist
    required_columns = ["date", "maxtemp_c", "maxtemp_f", "mintemp_c", "mintemp_f", 
                        "avgtemp_c", "avgtemp_f", "maxwind_mph", "maxwind_kph", 
                        "totalprecip_mm", "totalprecip_in", "totalsnow_cm", 
                        "avgvis_km", "avgvis_miles", "avghumidity", "daily_will_it_rain", 
                        "daily_chance_of_rain", "daily_will_it_snow", "daily_chance_of_snow", 
                        "uv", "sunrise", "sunset", "moonrise", "moonset", 
                        "moon_phase", "moon_illumination", "name", "region", "country", 
                        "lat", "lon", "tz_id", "condition"]
    for col in required_columns:
        if col not in weather_df.columns:
            weather_df[col] = None  # or 0 as appropriate

    # Ensure date columns are in datetime format for merging
    weather_df['date'] = pd.to_datetime(weather_df['date'])
    bookings_df['creation_date'] = pd.to_datetime(bookings_df['creation_date'])

    # Merge on the date
    merged_df = pd.merge(
        weather_df, 
        bookings_df, 
        left_on='date', 
        right_on='creation_date',
        how='left'
    )
    merged_df = merged_df.drop(columns=['creation_date'])
    merged_df['bookings_per_day'] = pd.to_numeric(merged_df['bookings_per_day'], errors='coerce')

    # Convert boolean-like columns to numeric
    merged_df['daily_will_it_rain'] = merged_df['daily_will_it_rain'].map({True: 1, False: 0}).fillna(0)
    merged_df['daily_will_it_snow'] = merged_df['daily_will_it_snow'].map({True: 1, False: 0}).fillna(0)
    
    # One-hot encode categorical columns like 'condition'
    merged_df = pd.get_dummies(merged_df, columns=['condition'], drop_first=True)
    
    # Clean up the avgtemp_f column, ensure it's numeric
    merged_df['avgtemp_f'] = pd.to_numeric(merged_df['avgtemp_f'], errors='coerce')  # Convert to numeric, coerce errors to NaN
    merged_df['avgtemp_f'] = merged_df['avgtemp_f'].fillna(0)  # Optionally replace NaNs with 0 or drop rows with NaN values
    
    # Check for any non-numeric values (debugging)
    print(merged_df['avgtemp_f'].head())  # Debugging step
    
    # Categorize `avgtemp_f` into predefined ranges
    temp_bins = [-float('inf'), 32, 50, 68, 85, float('inf')]  # Define temperature ranges (in Fahrenheit)
    temp_labels = ['<32F', '32-50F', '50-68F', '68-85F', '>85F']  # Labels for the bins
    
    # Ensure the number of bins matches the number of labels
    if len(temp_bins) - 1 != len(temp_labels):
        raise ValueError("The number of bins must be one more than the number of labels.")
    
    # Use pd.cut to categorize `avgtemp_f`
    merged_df['avgtemp_f_category'] = pd.cut(merged_df['avgtemp_f'], bins=temp_bins, labels=temp_labels)

    # One-hot encode the temperature categories
    merged_df = pd.get_dummies(merged_df, columns=['avgtemp_f_category'], drop_first=True)

    # Convert time columns ('sunrise' and 'sunset') to datetime and calculate duration
    merged_df['sunrise'] = pd.to_datetime(merged_df['sunrise'], format='%I:%M %p', errors='coerce')
    merged_df['sunset'] = pd.to_datetime(merged_df['sunset'], format='%I:%M %p', errors='coerce')
    merged_df['sun_duration'] = (merged_df['sunset'] - merged_df['sunrise']).dt.total_seconds() / 60  # duration in minutes

    return merged_df

# Function for correlation analysis, showing only top correlations
def analyze_correlation(merged_df, year, top_n=5):
    # Drop non-numeric columns before calculating correlation
    numeric_df = merged_df.select_dtypes(include=['number', 'bool'])
    
    # Calculate the correlation matrix
    correlation_matrix = numeric_df.corr()
    
    # Get absolute correlations with `bookings_per_day`, sort, and select top N
    top_correlations = correlation_matrix['bookings_per_day'].abs().sort_values(ascending=False)[1:top_n+1]
    
    # Save to text file
    with open(f'findings/top_correlations_{year}.txt', 'w') as file:
        file.write(f"\nTop {top_n} Correlations with Bookings per Day for {year}:\n")
        file.write(top_correlations.to_string())

    print(f"\nTop {top_n} Correlations with Bookings per Day for {year}:")
    print(top_correlations)

# Function to visualize correlations with bookings_per_day for all years by generating a focused heatmap
def visualize_all_years_correlations(all_years_df):
    # Select numeric columns and calculate correlations
    numeric_df = all_years_df.select_dtypes(include=['number', 'bool'])
    correlation_matrix = numeric_df.corr()
    
    # Focus only on the `bookings_per_day` correlation
    bookings_corr = correlation_matrix[['bookings_per_day']].drop('bookings_per_day')
    
    plt.figure(figsize=(8, 10))
    plt.title("Correlation with Bookings per Day (All Years Combined)")
    sns.heatmap(bookings_corr, annot=True, cmap='coolwarm', vmin=-1, vmax=1)
    plt.tight_layout()

    # Save the heatmap to the findings directory
    plt.savefig('findings/heatmap_all_years.png')
    plt.show()

# Main analysis flow
if __name__ == '__main__':
    # Create the findings directory if it doesn't exist
    os.makedirs('findings', exist_ok=True)
    
    # List of years you have data for
    years = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]
    
    # Initialize a list to hold all merged data
    all_years_data = []

    # Loop through each year and load the data
    for year in years:
        merged_data = load_and_merge_data(year)
        
        # Perform correlation analysis for the current year
        analyze_correlation(merged_data, year)
        
        # Visualize and save the heatmap for each year
        plt.figure(figsize=(8, 10))
        plt.title(f"Correlation with Bookings per Day ({year})")
        numeric_df = merged_data.select_dtypes(include=['number', 'bool'])
        correlation_matrix = numeric_df.corr()
        bookings_corr = correlation_matrix[['bookings_per_day']].drop('bookings_per_day')
        sns.heatmap(bookings_corr, annot=True, cmap='coolwarm', vmin=-1, vmax=1)
        plt.tight_layout()
        plt.savefig(f'findings/heatmap_{year}.png')
        plt.close()
        
        # Append the merged data to the list for all years combined
        all_years_data.append(merged_data)

    # Combine all dataframes into one for all years combined
    all_years_df = pd.concat(all_years_data, ignore_index=True)

    # Perform correlation analysis for all years combined
    analyze_correlation(all_years_df, "All Years")
    
    # Visualize correlations for all years combined
    visualize_all_years_correlations(all_years_df)