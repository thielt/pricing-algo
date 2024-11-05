package distributions

import 
(
	"fmt"
	"math"
	"math/rand"
)

// MARK: Math Helper Functions

// Calculates the mean of a dataset
func calculateMean(data []float64) float64 {
	sum := 0.0
	for _, value := range data {
		sum += value
	}
	return sum / float64(len(data))
}
	
// Calculates the variance of a dataset
func calculateVariance(data []float64, mean float64) float64 {
	sum := 0.0
	for _, value := range data {
		sum += (value - mean) * (value - mean)
	}
	return sum / float64(len(data))
}

// MARK: Continuous Distribution Functions

// Normal distribution
// PDF: f(x) = (1 / (σ√(2π))) * e^(-(x - μ)² / (2σ²))
func NormalDistribution(data []float64) {
	mean := calculateMean(data)
	variance := calculateVariance(data, mean)
	stdDev := math.Sqrt(variance)
	sample := rand.NormFloat64()*stdDev + mean
	fmt.Printf("Normal Distribution:\n Mean=%.2f, StdDev=%.2f\n Prediction (sample): %.2f\n\n", mean, stdDev, sample)
}

// Exponential distribution
// PDF: f(x; λ) = λ * e^(-λx), for x ≥ 0
func ExponentialDistribution(data []float64) {
	mean := calculateMean(data)
	rate := 1 / mean
	sample := rand.ExpFloat64() / rate
	fmt.Printf("Exponential Distribution:\n Rate=%.2f\n Prediction (sample): %.2f\n\n", rate, sample)
}

// Gamma distribution
// PDF: f(x; k, θ) = (x^(k-1) * e^(-x/θ)) / (θ^k * Γ(k))
// The shape parameter determines the form of the distribution.
// It influences the skewness and the peak of the distribution.

// The scale parameter stretches or compresses the distribution along the x-axis.
// It determines the scale of the distribution, affecting the spread of the data.
// Larger values of θ(theta) will lead to a wider distribution, while smaller values will make it narrower.

func GammaDistribution(data []float64) {
	mean := calculateMean(data)
	variance := calculateVariance(data, mean)
	shape := mean * mean / variance
	scale := variance / mean
	sample := gammaSample(shape, scale)
	fmt.Printf("Gamma Distribution:\n Shape=%.2f, Scale=%.2f\n Prediction (sample): %.2f\n\n", shape, scale, sample)
}

// Log-normal distribution
// If X is normal, then Y = e^X is log-normally distributed
// PDF: f(x; μ, σ) = (1 / (xσ√(2π))) * e^(-(ln(x) - μ)² / (2σ²))
func LogNormalDistribution(data []float64) {
	mean := calculateMean(data)
	variance := calculateVariance(data, mean)
	logMean := math.Log(mean)
	logStdDev := math.Sqrt(math.Log(1 + variance/(mean*mean)))
	sample := math.Exp(rand.NormFloat64()*logStdDev + logMean)
	fmt.Printf("Log-Normal Distribution:\n LogMean=%.2f, LogStdDev=%.2f\n Prediction (sample): %.2f\n\n", logMean, logStdDev, sample)
}

// MARK: Continous Distribution Helper Functions

// Gamma sampling (for illustration); real gamma sampling requires a library or more complex logic
func gammaSample(shape, scale float64) float64 {
	return rand.Float64() * shape * scale // Simplified; real implementations use specialized algorithms
}

// MARK: Discrete Distribution Functions
// Discrete distributions are used when the variable can take on a finite or countable number of values.
// Examples include counts of tickets issued or fixed ticket prices (e.g., $15, $30, $45).
// Use a discrete distribution when:
// - Ticket prices are fixed amounts (e.g., set fees for violations).
// - You want to model counts or frequencies of different ticket prices.

// Binomial distribution
// The binomial distribution models the number of successes in a fixed number of independent Bernoulli trials.
// Parameters:
// - n: number of trials
// - p: probability of success on each trial
// TODO not sure if this is really needed, what success are we looking for?
func BinomialDistribution(columnData []float64, trials int) []float64 {
	var samples []float64
	for _, p := range columnData {
		successes := 0
		for i := 0; i < trials; i++ {
			if rand.Float64() < p {
				successes++
			}
		}
		samples = append(samples, float64(successes))
	}
	fmt.Printf("Binomial Distribution (Probabilities=%v, Trials=%d): %v\n", columnData, trials, samples)
	return samples
}

// Poisson distribution
// The Poisson distribution models the number of events occurring in a fixed interval of time or space.
// Parameter:
// - λ (lambda): average number of events in the interval
// TODO not sure if this is really needed, what success are we looking for?
func PoissonDistribution(columnData []float64, n int) []float64 {
	// Calculate λ (mean of columnData)
	var sum float64
	for _, value := range columnData {
		sum += value
	}
	lambda := sum / float64(len(columnData))

	var samples []float64
	for i := 0; i < n; i++ {
		L := math.Exp(-lambda)
		k := 0
		p := 1.0
		for p >= L {
			k++
			p *= rand.Float64()
		}
		samples = append(samples, float64(k-1))
	}
	fmt.Printf("Poisson Distribution (λ=%.2f, Samples=%d): %v\n", lambda, n, samples)
	return samples
}

// Geometric distribution
// The geometric distribution models the number of trials until the first success.
// Parameter:
// - p: probability of success on each trial
// TODO not sure if this is really needed, what success are we looking for?
func GeometricDistribution(columnData []float64, trials int) []float64 {
	var samples []float64
	for _, p := range columnData {
		count := 0
		for i := 0; i < trials; i++ {
			if rand.Float64() < p {
				count++
				break // Success in first trial
			}
		}
		samples = append(samples, float64(count))
	}
	fmt.Printf("Geometric Distribution (Probabilities=%v, Trials=%d): %v\n", columnData, trials, samples)
	return samples
}

// MARK: Discrete Distribution Helper Functions

// Factorial function to calculate n!
func factorial(n int) float64 {
	if n == 0 {
		return 1
	}
	fact := 1.0
	for i := 1; i <= n; i++ {
		fact *= float64(i)
	}
	return fact
}

// Poisson sampling using Knuth's algorithm
func poissonSample(lambda float64) int {
	L := math.Exp(-lambda)
	k := 0
	p := 1.0
	for p > L {
		k++
		p *= rand.Float64()
	}
	return k - 1
}

// number of listings per day, for an area, check which weather events have distrinct impacts on bookings
// mean bookings on a rainy day etc

// models_mart.mart_bookings_bookings

// schema from joe
// csv from chris witte