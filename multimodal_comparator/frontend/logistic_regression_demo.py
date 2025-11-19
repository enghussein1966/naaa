#!/usr/bin/env python3
"""
Medical AI: Logistic Regression Demo
A Python script demonstrating logistic regression concepts in medical contexts.
"""

import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_curve, auc, classification_report
from sklearn.model_selection import train_test_split
import pandas as pd

class MedicalLogisticRegressionDemo:
    def __init__(self):
        self.model = LogisticRegression(random_state=42)
        self.feature_names = ['Age', 'Glucose', 'BMI', 'Blood_Pressure', 'Smoking', 'Family_History']
        
    def generate_medical_data(self, n_samples=1000):
        """Generate synthetic medical data for diabetes prediction"""
        np.random.seed(42)
        
        # Generate realistic medical features
        age = np.random.normal(55, 15, n_samples)
        glucose = np.random.normal(120, 30, n_samples)
        bmi = np.random.normal(28, 5, n_samples)
        blood_pressure = np.random.normal(140, 20, n_samples)
        smoking = np.random.binomial(1, 0.3, n_samples)
        family_history = np.random.binomial(1, 0.4, n_samples)
        
        # Create feature matrix
        X = np.column_stack([age, glucose, bmi, blood_pressure, smoking, family_history])
        
        # Generate diabetes risk based on realistic medical relationships
        # Higher glucose, age, BMI, and family history increase risk
        risk_score = (
            0.05 * age + 
            0.02 * glucose + 
            0.08 * bmi + 
            0.01 * blood_pressure + 
            0.5 * smoking + 
            0.8 * family_history - 8.5
        )
        
        # Convert to probabilities using sigmoid function
        probabilities = 1 / (1 + np.exp(-risk_score))
        
        # Generate binary outcomes
        y = np.random.binomial(1, probabilities)
        
        return X, y
    
    def sigmoid_function(self, z):
        """Sigmoid function: 1 / (1 + e^(-z))"""
        return 1 / (1 + np.exp(-z))
    
    def plot_sigmoid_function(self):
        """Plot the sigmoid function"""
        z = np.linspace(-6, 6, 100)
        sigmoid = self.sigmoid_function(z)
        
        plt.figure(figsize=(10, 6))
        plt.plot(z, sigmoid, 'b-', linewidth=3, label='Sigmoid Function')
        plt.plot([-6, 6], [0.5, 0.5], 'r--', alpha=0.7, label='Decision Threshold (0.5)')
        plt.xlabel('Log-Odds (z)', fontsize=12)
        plt.ylabel('Probability P(y=1)', fontsize=12)
        plt.title('Sigmoid Function: P(y=1|x) = 1/(1 + e^(-z))', fontsize=14)
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.tight_layout()
        plt.savefig('sigmoid_function.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def train_model(self, X, y):
        """Train logistic regression model"""
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        self.model.fit(X_train, y_train)
        
        # Get predictions
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        return X_train, X_test, y_train, y_test, y_pred, y_pred_proba
    
    def analyze_coefficients(self):
        """Analyze and display model coefficients"""
        coefficients = self.model.coef_[0]
        intercept = self.model.intercept_[0]
        
        print("🔬 Medical Logistic Regression Model Analysis")
        print("=" * 50)
        print(f"Intercept (β₀): {intercept:.3f}")
        print("\nFeature Coefficients:")
        print("-" * 30)
        
        for i, (feature, coef) in enumerate(zip(self.feature_names, coefficients)):
            odds_ratio = np.exp(coef)
            print(f"{feature:15} | β = {coef:6.3f} | Odds Ratio = {odds_ratio:.3f}")
        
        print("\n📊 Medical Interpretation:")
        print("-" * 30)
        for feature, coef in zip(self.feature_names, coefficients):
            odds_ratio = np.exp(coef)
            if coef > 0:
                print(f"• {feature}: Each unit increase multiplies diabetes risk by {odds_ratio:.2f}x")
            else:
                print(f"• {feature}: Each unit increase reduces diabetes risk by {(1-odds_ratio)*100:.1f}%")
    
    def plot_roc_curve(self, y_test, y_pred_proba):
        """Plot ROC curve"""
        fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
        roc_auc = auc(fpr, tpr)
        
        plt.figure(figsize=(8, 6))
        plt.plot(fpr, tpr, color='darkorange', lw=2, 
                label=f'ROC curve (AUC = {roc_auc:.3f})')
        plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', 
                label='Random classifier')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate (1 - Specificity)', fontsize=12)
        plt.ylabel('True Positive Rate (Sensitivity)', fontsize=12)
        plt.title('ROC Curve - Diabetes Prediction Model', fontsize=14)
        plt.legend(loc="lower right")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('roc_curve.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        return roc_auc
    
    def evaluate_model(self, y_test, y_pred, y_pred_proba):
        """Evaluate model performance"""
        print("\n📊 Model Performance Metrics")
        print("=" * 40)
        
        # Calculate metrics
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
        
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        
        print(f"Accuracy:  {accuracy:.3f}")
        print(f"Precision: {precision:.3f}")
        print(f"Recall:    {recall:.3f}")
        print(f"F1-Score:  {f1:.3f}")
        
        # ROC AUC
        roc_auc = self.plot_roc_curve(y_test, y_pred_proba)
        print(f"ROC AUC:   {roc_auc:.3f}")
        
        # Medical interpretation
        print("\n🏥 Medical Interpretation:")
        print("-" * 30)
        if roc_auc >= 0.9:
            print("• Excellent discriminative ability")
        elif roc_auc >= 0.8:
            print("• Good discriminative ability")
        elif roc_auc >= 0.7:
            print("• Fair discriminative ability")
        else:
            print("• Poor discriminative ability")
        
        if recall >= 0.8:
            print("• High sensitivity - good at detecting diabetes cases")
        else:
            print("• Moderate sensitivity - may miss some diabetes cases")
    
    def demonstrate_prediction(self):
        """Demonstrate prediction for a sample patient"""
        print("\n🎯 Sample Patient Prediction")
        print("=" * 40)
        
        # Sample patient data
        patient_data = np.array([[
            55,    # Age
            180,   # Glucose (mg/dL)
            28,    # BMI
            145,   # Blood Pressure (systolic)
            1,     # Smoking (1 = yes, 0 = no)
            1      # Family History (1 = yes, 0 = no)
        ]])
        
        # Make prediction
        probability = self.model.predict_proba(patient_data)[0, 1]
        prediction = self.model.predict(patient_data)[0]
        
        print("Patient Profile:")
        print(f"• Age: 55 years")
        print(f"• Glucose: 180 mg/dL (High)")
        print(f"• BMI: 28 (Overweight)")
        print(f"• Blood Pressure: 145 mmHg (High)")
        print(f"• Smoking: Yes")
        print(f"• Family History: Yes")
        
        print(f"\n📊 Prediction Results:")
        print(f"• Diabetes Probability: {probability:.1%}")
        print(f"• Risk Level: {'HIGH RISK' if probability >= 0.7 else 'MEDIUM RISK' if probability >= 0.4 else 'LOW RISK'}")
        print(f"• Classification: {'Diabetic' if prediction == 1 else 'Non-diabetic'}")
        
        # Medical recommendation
        if probability >= 0.7:
            recommendation = "Immediate medical consultation recommended. Monitor blood glucose closely."
        elif probability >= 0.4:
            recommendation = "Regular monitoring advised. Consider lifestyle modifications."
        else:
            recommendation = "Continue regular health monitoring. Maintain healthy lifestyle."
        
        print(f"\n💡 Medical Recommendation:")
        print(f"• {recommendation}")
    
    def run_demo(self):
        """Run the complete demonstration"""
        print("🧬 Medical AI: Logistic Regression Demo")
        print("=" * 50)
        
        # Generate data
        print("📊 Generating synthetic medical data...")
        X, y = self.generate_medical_data()
        
        # Plot sigmoid function
        print("📈 Plotting sigmoid function...")
        self.plot_sigmoid_function()
        
        # Train model
        print("🤖 Training logistic regression model...")
        X_train, X_test, y_train, y_test, y_pred, y_pred_proba = self.train_model(X, y)
        
        # Analyze coefficients
        self.analyze_coefficients()
        
        # Evaluate model
        self.evaluate_model(y_test, y_pred, y_pred_proba)
        
        # Demonstrate prediction
        self.demonstrate_prediction()
        
        print("\n✅ Demo completed successfully!")
        print("📁 Generated files: sigmoid_function.png, roc_curve.png")

def main():
    """Main function to run the demo"""
    demo = MedicalLogisticRegressionDemo()
    demo.run_demo()

if __name__ == "__main__":
    main() 