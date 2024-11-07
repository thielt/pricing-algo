package main

import (
	"encoding/json"
	"fmt"
	"os"
	"strconv"

	"pricing-algo-api/distributions"
)

// Load data from JSON file, modified to handle mixed types (string and float64)
func loadData(filePath string) (map[string][]float64, error) {
	file, err := os.Open(filePath)
	if err != nil {
		return nil, err
	}
	defer file.Close()

	// Decode into a slice of maps, assuming each item could contain float64 or string values
	var records []map[string]interface{}
	if err := json.NewDecoder(file).Decode(&records); err != nil {
		return nil, err
	}

	// Transform the slice of maps into a map of slices, converting strings to floats as needed
	data := make(map[string][]float64)
	for _, record := range records {
		for key, value := range record {
			var floatValue float64
			switch v := value.(type) {
			case float64:
				floatValue = v
			case string:
				parsedValue, err := strconv.ParseFloat(v, 64)
				if err != nil {
					fmt.Printf("Warning: Skipping non-numeric value in key %s: %v\n", key, v)
					continue
				}
				floatValue = parsedValue
			default:
				fmt.Printf("Warning: Skipping unsupported type for key %s: %v\n", key, v)
				continue
			}
			data[key] = append(data[key], floatValue)
		}
	}

	return data, nil
}

// Determine if the distribution is discrete or continuous
func determineDistributionType(columnData []float64) string {
	isDiscrete := true
	for _, value := range columnData {
		// Check if the value has a fractional part
		if value != float64(int(value)) {
			isDiscrete = false
			break
		}
	}

	if isDiscrete {
		return "Discrete"
	}
	return "Continuous"
}

func main() {
	var sampleSize int = 500
	var fileName string = "data/weather_data_chunk_0.json"

	// Load data from JSON file
	data, err := loadData(fileName)
	if err != nil {
		fmt.Printf("Error loading data: %v\n", err)
		return
	}

	// Analyze each column in the loaded data
	for columnName, columnData := range data {
		fmt.Printf("Analyzing column: %s\n", columnName)

		// Determine the distribution type
		distributionType := determineDistributionType(columnData)
		fmt.Printf("Distribution Type: %s\n", distributionType)

		// Call distribution analysis functions based on type
		switch distributionType {
		case "Discrete":
			distributions.PoissonDistribution(columnData, sampleSize)
			distributions.BinomialDistribution(columnData, sampleSize)
			distributions.GeometricDistribution(columnData, sampleSize)
		case "Continuous":
			distributions.NormalDistribution(columnData)
			distributions.ExponentialDistribution(columnData)
			distributions.GammaDistribution(columnData)
			distributions.LogNormalDistribution(columnData)
		}
	}
}