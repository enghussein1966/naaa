// Medical AI Logistic Regression Interactive System

class MedicalLogisticRegression {
    constructor() {
        this.initializeNavigation();
        this.initializeCharts();
        this.initializeInteractiveDemo();
        this.setupEventListeners();
    }

    // Navigation System
    initializeNavigation() {
        const navButtons = document.querySelectorAll('.nav-btn');
        const sections = document.querySelectorAll('.section');

        navButtons.forEach(button => {
            button.addEventListener('click', () => {
                const targetSection = button.getAttribute('data-section');
                
                // Update active button
                navButtons.forEach(btn => btn.classList.remove('active'));
                button.classList.add('active');
                
                // Show target section
                sections.forEach(section => {
                    section.classList.remove('active');
                    if (section.id === targetSection) {
                        section.classList.add('active');
                    }
                });
            });
        });
    }

    // Initialize Charts
    initializeCharts() {
        this.createSigmoidChart();
        this.createROCChart();
    }

    // Sigmoid Function Chart
    createSigmoidChart() {
        const ctx = document.getElementById('sigmoidChart');
        if (!ctx) return;

        const xValues = [];
        const yValues = [];
        
        // Generate sigmoid function data
        for (let x = -6; x <= 6; x += 0.1) {
            xValues.push(x);
            yValues.push(1 / (1 + Math.exp(-x)));
        }

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: xValues,
                datasets: [{
                    label: 'Sigmoid Function',
                    data: yValues,
                    borderColor: '#667eea',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Sigmoid Function: P(y=1|x) = 1/(1 + e^(-z))',
                        font: {
                            size: 16
                        }
                    },
                    legend: {
                        display: false
                    }
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: 'Log-Odds (z)'
                        },
                        grid: {
                            color: 'rgba(0,0,0,0.1)'
                        }
                    },
                    y: {
                        title: {
                            display: true,
                            text: 'Probability P(y=1)'
                        },
                        min: 0,
                        max: 1,
                        grid: {
                            color: 'rgba(0,0,0,0.1)'
                        }
                    }
                }
            }
        });
    }

    // ROC Curve Chart
    createROCChart() {
        const ctx = document.getElementById('rocChart');
        if (!ctx) return;

        // Sample ROC curve data (in practice, this would come from model evaluation)
        const fpr = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0];
        const tpr = [0, 0.3, 0.5, 0.65, 0.75, 0.82, 0.87, 0.91, 0.94, 0.97, 1.0];

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: fpr.map(x => (x * 100).toFixed(0) + '%'),
                datasets: [{
                    label: 'ROC Curve',
                    data: tpr.map(y => y * 100),
                    borderColor: '#667eea',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    borderWidth: 3,
                    fill: false,
                    tension: 0.4
                }, {
                    label: 'Random Classifier',
                    data: fpr.map(x => x * 100),
                    borderColor: '#95a5a6',
                    backgroundColor: 'transparent',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    fill: false
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'ROC Curve - Diabetes Prediction Model',
                        font: {
                            size: 16
                        }
                    },
                    legend: {
                        display: true,
                        position: 'top'
                    }
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: 'False Positive Rate (1 - Specificity)'
                        },
                        min: 0,
                        max: 100,
                        grid: {
                            color: 'rgba(0,0,0,0.1)'
                        }
                    },
                    y: {
                        title: {
                            display: true,
                            text: 'True Positive Rate (Sensitivity)'
                        },
                        min: 0,
                        max: 100,
                        grid: {
                            color: 'rgba(0,0,0,0.1)'
                        }
                    }
                }
            }
        });
    }

    // Interactive Demo
    initializeInteractiveDemo() {
        const predictBtn = document.getElementById('predictBtn');
        if (predictBtn) {
            predictBtn.addEventListener('click', () => {
                this.makePrediction();
            });
        }
    }

    // Logistic Regression Prediction
    makePrediction() {
        // Get patient data
        const age = parseFloat(document.getElementById('age').value);
        const glucose = parseFloat(document.getElementById('glucose').value);
        const bmi = parseFloat(document.getElementById('bmi').value);
        const bp = parseFloat(document.getElementById('bp').value);
        const smoking = parseInt(document.getElementById('smoking').value);
        const family = parseInt(document.getElementById('family').value);

        // Model coefficients (simplified for demo)
        const coefficients = {
            intercept: -8.5,
            age: 0.05,
            glucose: 0.02,
            bmi: 0.08,
            bp: 0.01,
            smoking: 0.5,
            family: 0.8
        };

        // Calculate log-odds
        const logOdds = coefficients.intercept +
            coefficients.age * age +
            coefficients.glucose * glucose +
            coefficients.bmi * bmi +
            coefficients.bp * bp +
            coefficients.smoking * smoking +
            coefficients.family * family;

        // Calculate probability using sigmoid function
        const probability = 1 / (1 + Math.exp(-logOdds));

        // Update UI
        this.updatePredictionDisplay(probability, {age, glucose, bmi, bp, smoking, family});
    }

    // Update prediction display
    updatePredictionDisplay(probability, features) {
        const probabilityElement = document.getElementById('probabilityValue');
        const riskTextElement = document.getElementById('riskText');
        const recommendationElement = document.getElementById('recommendationText');
        const riskLevelElement = document.getElementById('riskLevel');

        // Update probability
        probabilityElement.textContent = (probability * 100).toFixed(1) + '%';

        // Determine risk level
        let riskLevel, riskClass, recommendation;
        
        if (probability >= 0.7) {
            riskLevel = 'HIGH RISK';
            riskClass = 'high-risk';
            recommendation = `Patient shows high risk factors. Recommend immediate medical consultation, blood glucose monitoring, and lifestyle modifications. Consider referral to endocrinologist.`;
        } else if (probability >= 0.4) {
            riskLevel = 'MEDIUM RISK';
            riskClass = 'medium-risk';
            recommendation = `Patient shows moderate risk factors. Recommend regular monitoring, lifestyle changes, and follow-up in 3-6 months. Consider preventive measures.`;
        } else {
            riskLevel = 'LOW RISK';
            riskClass = 'low-risk';
            recommendation = `Patient shows low risk factors. Continue regular health monitoring and maintain healthy lifestyle. Annual check-ups recommended.`;
        }

        // Update risk level
        riskTextElement.textContent = riskLevel;
        riskLevelElement.className = `risk-level ${riskClass}`;

        // Update recommendation
        recommendationElement.textContent = recommendation;

        // Add animation
        probabilityElement.classList.add('pulse');
        setTimeout(() => {
            probabilityElement.classList.remove('pulse');
        }, 2000);
    }

    // Setup additional event listeners
    setupEventListeners() {
        // Real-time prediction updates
        const formInputs = document.querySelectorAll('#patientForm input, #patientForm select');
        formInputs.forEach(input => {
            input.addEventListener('change', () => {
                // Auto-predict after a short delay
                setTimeout(() => {
                    this.makePrediction();
                }, 500);
            });
        });

        // Add smooth scrolling for navigation
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth'
                    });
                }
            });
        });
    }

    // Mathematical calculations for educational purposes
    calculateOddsRatio(coefficient) {
        return Math.exp(coefficient);
    }

    calculateProbabilityChange(coefficient, featureChange) {
        const oddsRatio = this.calculateOddsRatio(coefficient * featureChange);
        return (oddsRatio - 1) * 100;
    }

    // Update coefficients table with interactive calculations
    updateCoefficientsTable() {
        const table = document.getElementById('coefficientsTable');
        if (!table) return;

        const coefficients = {
            'Age': 0.05,
            'Glucose': 0.02,
            'BMI': 0.08,
            'Blood Pressure': 0.01,
            'Smoking': 0.5,
            'Family History': 0.8
        };

        const rows = table.querySelectorAll('tr');
        let rowIndex = 0;

        Object.entries(coefficients).forEach(([feature, coef]) => {
            if (rows[rowIndex]) {
                const cells = rows[rowIndex].querySelectorAll('td');
                if (cells.length >= 3) {
                    cells[1].textContent = coef.toFixed(2);
                    cells[2].textContent = this.calculateOddsRatio(coef).toFixed(2);
                    
                    // Update medical impact description
                    let impact = '';
                    if (feature === 'Age') {
                        impact = `Each year increases risk by ${(this.calculateOddsRatio(coef) - 1) * 100}%`;
                    } else if (feature === 'Glucose') {
                        impact = `Each mg/dL increases risk by ${(this.calculateOddsRatio(coef) - 1) * 100}%`;
                    } else if (feature === 'BMI') {
                        impact = `Each BMI unit increases risk by ${(this.calculateOddsRatio(coef) - 1) * 100}%`;
                    } else if (feature === 'Blood Pressure') {
                        impact = `Each mmHg increases risk by ${(this.calculateOddsRatio(coef) - 1) * 100}%`;
                    } else if (feature === 'Smoking') {
                        impact = `Smoking increases risk by ${(this.calculateOddsRatio(coef) - 1) * 100}%`;
                    } else if (feature === 'Family History') {
                        impact = `Family history increases risk by ${(this.calculateOddsRatio(coef) - 1) * 100}%`;
                    }
                    
                    cells[3].textContent = impact;
                }
                rowIndex++;
            }
        });
    }
}

// Medical considerations and best practices
class MedicalConsiderations {
    static getMedicalGuidelines() {
        return {
            sensitivity: "High sensitivity is crucial to avoid missing patients with the condition",
            specificity: "High specificity reduces unnecessary anxiety and medical costs",
            costBenefit: "Consider the cost of false positives vs. false negatives",
            population: "Validate models on your specific patient population",
            temporal: "Medical knowledge evolves - update models regularly",
            interpretability: "Logistic regression provides clear feature importance",
            regulatory: "Ensure compliance with medical device regulations"
        };
    }

    static getRiskFactors() {
        return {
            diabetes: {
                high: ['Glucose > 140 mg/dL', 'BMI > 30', 'Age > 45', 'Family History'],
                moderate: ['Glucose 100-140 mg/dL', 'BMI 25-30', 'Age 35-45'],
                low: ['Glucose < 100 mg/dL', 'BMI < 25', 'Age < 35', 'No family history']
            },
            heartDisease: {
                high: ['Age > 65', 'High blood pressure', 'High cholesterol', 'Smoking'],
                moderate: ['Age 45-65', 'Moderate blood pressure', 'Moderate cholesterol'],
                low: ['Age < 45', 'Normal blood pressure', 'Normal cholesterol', 'No smoking']
            }
        };
    }
}

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    const app = new MedicalLogisticRegression();
    
    // Initialize coefficients table
    app.updateCoefficientsTable();
    
    // Add medical guidelines
    console.log('Medical AI Logistic Regression System Initialized');
    console.log('Medical Guidelines:', MedicalConsiderations.getMedicalGuidelines());
    
    // Add educational tooltips
    addEducationalTooltips();
});

// Add educational tooltips for medical terms
function addEducationalTooltips() {
    const medicalTerms = {
        'sensitivity': 'Ability to correctly identify patients with the condition (true positive rate)',
        'specificity': 'Ability to correctly identify patients without the condition (true negative rate)',
        'odds ratio': 'How much more likely an outcome is given a particular exposure',
        'log-odds': 'Natural logarithm of the odds ratio, used in logistic regression',
        'AUC-ROC': 'Area Under the Curve - Receiver Operating Characteristic, measures model performance',
        'biomarker': 'A measurable indicator of a biological state or condition'
    };

    // Add tooltips to medical terms in the content
    Object.entries(medicalTerms).forEach(([term, definition]) => {
        const elements = document.querySelectorAll(`[data-term="${term}"]`);
        elements.forEach(element => {
            element.title = definition;
            element.style.cursor = 'help';
            element.style.textDecoration = 'underline dotted';
        });
    });
}

// Export for potential use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { MedicalLogisticRegression, MedicalConsiderations };
} 