import json
import pandas as pd
import matplotlib.pyplot as plt

# Function to load and merge data for a specific year
def load_and_merge_data(year):
    # Load weather data for the given year
    with open(f'data/{year}_weather_data.json', 'r') as file:
        weather_data = json.load(file)
    
    # Load bookings data
    with open('data/bookings.json', 'r') as file:
        bookings_data = json.load(file)
    
    # Convert JSON data to DataFrames
    weather_df = pd.DataFrame(weather_data)
    bookings_df = pd.DataFrame(bookings_data)

    # Ensure date columns are in datetime format for merging
    weather_df['date'] = pd.to_datetime(weather_df['date'])
    bookings_df['creation_date'] = pd.to_datetime(bookings_df['creation_date'])

    # Merge on the date
    merged_df = pd.merge(
        weather_df, 
        bookings_df, 
        left_on='date', 
        right_on='creation_date',
        how='inner'
    )
    merged_df = merged_df.drop(columns=['creation_date'])
    merged_df['bookings_per_day'] = pd.to_numeric(merged_df['bookings_per_day'], errors='coerce')

    # Convert boolean-like columns to numeric
    merged_df['daily_will_it_rain'] = merged_df['daily_will_it_rain'].map({True: 1, False: 0}).fillna(0)
    merged_df['daily_will_it_snow'] = merged_df['daily_will_it_snow'].map({True: 1, False: 0}).fillna(0)
    
    # One-hot encode categorical columns like 'condition'
    merged_df = pd.get_dummies(merged_df, columns=['condition'], drop_first=True)

    # Convert time columns ('sunrise' and 'sunset') to datetime and calculate duration
    merged_df['sunrise'] = pd.to_datetime(merged_df['sunrise'], format='%I:%M %p', errors='coerce')
    merged_df['sunset'] = pd.to_datetime(merged_df['sunset'], format='%I:%M %p', errors='coerce')
    merged_df['sun_duration'] = (merged_df['sunset'] - merged_df['sunrise']).dt.total_seconds() / 60  # duration in minutes

    return merged_df

# Function for correlation analysis
def analyze_correlation(merged_df, year):
    # Drop non-numeric columns before calculating correlation
    numeric_df = merged_df.select_dtypes(include=['number', 'bool'])
    
    # Calculate the correlation matrix
    correlation_matrix = numeric_df.corr()
    print(f"\nCorrelation Matrix for {year}:")
    print(correlation_matrix['bookings_per_day'].sort_values(ascending=False))

# Function to visualize correlations for all years
def visualize_all_years_correlations(all_years_df):
    numeric_df = all_years_df.select_dtypes(include=['number', 'bool'])
    correlation_matrix = numeric_df.corr()
    
    plt.figure(figsize=(12, 8))
    plt.title("Correlation Matrix (All Years Combined)")
    plt.imshow(correlation_matrix, cmap='coolwarm', interpolation='none')
    plt.colorbar()
    plt.xticks(range(len(correlation_matrix.columns)), correlation_matrix.columns, rotation=90)
    plt.yticks(range(len(correlation_matrix.columns)), correlation_matrix.columns)
    plt.show()

# Main analysis flow
if __name__ == '__main__':
    # List of years you have data for
    years = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]  # Add more years as needed
    
    # Initialize a list to hold all merged data
    all_years_data = []

    # Loop through each year and load the data
    for year in years:
        merged_data = load_and_merge_data(year)
        
        # Perform correlation analysis for the current year
        analyze_correlation(merged_data, year)
        
        # Append the merged data to the list for all years combined
        all_years_data.append(merged_data)

    # Combine all dataframes into one for all years combined
    all_years_df = pd.concat(all_years_data, ignore_index=True)
    
    # Visualize correlations for all years combined
    visualize_all_years_correlations(all_years_df)
