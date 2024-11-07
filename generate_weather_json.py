import csv
import json
import os
from collections import defaultdict

# Create the output directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Initialize a dictionary to hold lists of rows for each year
yearly_data = defaultdict(list)

# Open the CSV file
with open('data/weather.csv', 'r') as csvfile:
    csv_reader = csv.DictReader(csvfile)  # Reading the CSV as a dictionary

    # Process each row in the CSV
    for row in csv_reader:
        # Extract the year from the 'date' column (assuming date format is YYYY-MM-DD)
        year = row['date'].split('-')[0]
        
        # Append the row to the list for that year
        yearly_data[year].append(row)

# Write each year's data to a separate JSON file
for year, data in yearly_data.items():
    with open(f'data/{year}_weather_data.json', 'w') as jsonfile:
        json.dump(data, jsonfile)

print("JSON files generated for each year.")
