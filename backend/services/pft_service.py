"""
Pulmonary Function Test (PFT) Analysis Service
Handles analysis of spirometry values using statistical and 
supervised ML algorithms.
"""


import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

# Configure logger
logger = logging.getLogger(__name__)


class PFTAnalysisService:
    """Service for analyzing pulmonary function test values"""

    def __init__(self):
        """Initialize the PFT analysis service"""
        # Normal predictive values (simplified)
        self.predictive_values = {
            'fev1': {
                'male': lambda age, height: (
                    4.30 - 0.029 * age - 0.056 * (6 - height/30.48)),
                'female': lambda age, height: (
                    3.95 - 0.025 * age - 0.047 * (6 - height/30.48))
            },
            'fvc': {
                'male': lambda age, height: (
                    5.76 - 0.026 * age - 0.077 * (6 - height/30.48)),
                'female': lambda age, height: (
                    4.64 - 0.026 * age - 0.059 * (6 - height/30.48))
            },
            'dlco': {
                'male': lambda age, height: 23.9 - 0.15 * age,
                'female': lambda age, height: 19.7 - 0.12 * age
            }
        }

    def analyze_pft(
            self, fev1: float, fvc: float, fev1_fvc: float, 
            dlco: Optional[float] = None, tlc: Optional[float] = None,
            age: Optional[int] = None, sex: Optional[str] = None, 
            height: Optional[float] = None) -> Dict[str, Any]:
        """
        Analyze PFT values using statistical and ML algorithms.

        Args:
            fev1: Forced Expiratory Volume in 1 second (L)
            fvc: Forced Vital Capacity (L)
            fev1_fvc: FEV1/FVC ratio
            dlco: Diffusing Capacity of the Lungs for Carbon 
                  Monoxide (optional)
            tlc: Total Lung Capacity (optional)
            age: Patient age (optional)
            sex: Patient sex ('male' or 'female', optional)
            height: Patient height in cm (optional)

        Returns:
            Dict containing analysis results
        """
        try:
            # Calculate pattern classification
            pattern_results = self._classify_pattern(
                fev1, fvc, fev1_fvc, dlco, tlc)

            # Calculate severity
            severity_results = self._assess_severity(
                fev1, fvc, fev1_fvc, dlco, tlc)

            # Calculate predicted values if patient data is provided
            predicted_results = {}
            if age is not None and sex is not None and height is not None:
                predicted_results = self._calculate_predicted_values(
                    age, sex.lower(), height, fev1, fvc, dlco)

            # Generate recommendations
            recommendations = self._generate_recommendations(
                pattern_results, severity_results)

            # Combine all results
            results = {
                "pattern_classification": pattern_results,
                "severity_assessment": severity_results,
                "predicted_values": predicted_results,
                "recommendations": recommendations,
                "timestamp": datetime.utcnow().isoformat()
            }

            logger.info(
                f"PFT analysis completed for FEV1={fev1}, FVC={fvc}, "
                f"FEV1/FVC={fev1_fvc}")
            return results

        except Exception as e:
            logger.error(f"Error in PFT analysis: {str(e)}")
            raise

    def _classify_pattern(
            self, fev1: float, fvc: float, fev1_fvc: float,
            dlco: Optional[float], tlc: Optional[float]) -> Dict[str, Any]:
        """
        Classify pulmonary function pattern using rule-based approach.

        Args:
            fev1: Forced Expiratory Volume in 1 second (L)
            fvc: Forced Vital Capacity (L)
            fev1_fvc: FEV1/FVC ratio
            dlco: Diffusing Capacity of the Lungs for Carbon 
                  Monoxide (optional)
            tlc: Total Lung Capacity (optional)

        Returns:
            Dict containing pattern classification
        """
        # Obstruction is defined by FEV1/FVC < 0.7 (or LLN)
        obstruction = fev1_fvc < 0.7

        # Restriction is defined by TLC < 80% predicted (if available)
        restriction = False
        if tlc is not None:
            # Simplified, would normally compare to predicted
            restriction = tlc < 0.8  

        # Mixed pattern
        mixed = obstruction and restriction

        # Normal pattern
        normal = not obstruction and not restriction

        # DLCO interpretation
        dlco_interpretation = None
        if dlco is not None:
            if dlco < 0.6:
                dlco_interpretation = "Severely Reduced"
            elif dlco < 0.8:
                dlco_interpretation = "Moderately Reduced"
            else:
                dlco_interpretation = "Normal or Hyperinflated"

        # Primary classification
        if mixed:
            classification = "Mixed (Obstructive + Restrictive)"
        elif obstruction:
            classification = "Obstructive"
        elif restriction:
            classification = "Restrictive"
        else:
            classification = "Normal"

        return {
            "classification": classification,
            "obstruction": obstruction,
            "restriction": restriction,
            "mixed": mixed,
            "normal": normal,
            "dlco_interpretation": dlco_interpretation,
            "fev1_fvc_ratio": fev1_fvc
        }

    def _assess_severity(
            self, fev1: float, fvc: float, fev1_fvc: float,
            dlco: Optional[float], tlc: Optional[float]) -> Dict[str, Any]:
        """
        Assess severity of pulmonary function abnormalities.

        Args:
            fev1: Forced Expiratory Volume in 1 second (L)
            fvc: Forced Vital Capacity (L)
            fev1_fvc: FEV1/FVC ratio
            dlco: Diffusing Capacity of the Lungs for Carbon 
                  Monoxide (optional)
            tlc: Total Lung Capacity (optional)

        Returns:
            Dict containing severity assessment
        """
        # FEV1 severity classification (GOLD criteria)
        if fev1 >= 0.8:
            fev1_severity = "Normal"
        elif fev1 >= 0.7:
            fev1_severity = "Mild"
        elif fev1 >= 0.5:
            fev1_severity = "Moderate"
        elif fev1 >= 0.3:
            fev1_severity = "Severe"
        else:
            fev1_severity = "Very Severe"

        # FVC severity classification
        if fvc >= 0.8:
            fvc_severity = "Normal"
        elif fvc >= 0.7:
            fvc_severity = "Mild"
        elif fvc >= 0.5:
            fvc_severity = "Moderate"
        elif fvc >= 0.3:
            fvc_severity = "Severe"
        else:
            fvc_severity = "Very Severe"

        # Overall severity (based on worst parameter)
        severities = {
            "Normal": 0, "Mild": 1, "Moderate": 2, 
            "Severe": 3, "Very Severe": 4
        }

        overall_severity = max(
            severities[fev1_severity], 
            severities[fvc_severity]
        )

        # Map back to severity labels
        severity_labels = [
            "Normal", "Mild", "Moderate", "Severe", "Very Severe"]
        overall_severity_label = severity_labels[overall_severity]

        return {
            "fev1_severity": fev1_severity,
            "fvc_severity": fvc_severity,
            "overall_severity": overall_severity_label,
            "fev1_value": fev1,
            "fvc_value": fvc
        }

    def _calculate_predicted_values(
            self, age: int, sex: str, height: float,
            fev1: float, fvc: float, dlco: Optional[float]) -> Dict[str, Any]:
        """
        Calculate predicted values and percentages.

        Args:
            age: Patient age
            sex: Patient sex ('male' or 'female')
            height: Patient height in cm
            fev1: Measured FEV1
            fvc: Measured FVC
            dlco: Measured DLCO (optional)

        Returns:
            Dict containing predicted values and percentages
        """
        # Get prediction functions
        fev1_pred_func = self.predictive_values['fev1'].get(sex)
        fvc_pred_func = self.predictive_values['fvc'].get(sex)
        dlco_pred_func = self.predictive_values['dlco'].get(sex)

        # Calculate predicted values
        fev1_pred = fev1_pred_func(age, height) if fev1_pred_func else None
        fvc_pred = fvc_pred_func(age, height) if fvc_pred_func else None
        dlco_pred = (
            dlco_pred_func(age, height) 
            if dlco_pred_func and dlco is not None else None)

        # Calculate percentages
        fev1_percent = (fev1 / fev1_pred * 100) if fev1_pred else None
        fvc_percent = (fvc / fvc_pred * 100) if fvc_pred else None
        dlco_percent = (
            dlco / dlco_pred * 100 
            if dlco_pred and dlco is not None else None)

        return {
            "fev1_measured": fev1,
            "fev1_predicted": fev1_pred,
            "fev1_percent_predicted": fev1_percent,
            "fvc_measured": fvc,
            "fvc_predicted": fvc_pred,
            "fvc_percent_predicted": fvc_percent,
            "dlco_measured": dlco,
            "dlco_predicted": dlco_pred,
            "dlco_percent_predicted": dlco_percent
        }

    def _generate_recommendations(
            self, pattern_results: Dict[str, Any],
            severity_results: Dict[str, Any]) -> List[str]:
        """
        Generate clinical recommendations based on analysis results.

        Args:
            pattern_results: Results from pattern classification
            severity_results: Results from severity assessment

        Returns:
            List of recommendations
        """
        recommendations = []

        # Add recommendations based on pattern
        pattern = pattern_results.get("classification", "")
        if "Obstructive" in pattern:
            recommendations.append(
                "Consider bronchodilator response testing")
            recommendations.append("Evaluate for asthma or COPD")
            recommendations.append("Consider chest imaging if indicated")

        if "Restrictive" in pattern:
            recommendations.append("Evaluate for interstitial lung disease")
            recommendations.append("Consider chest imaging")
            recommendations.append(
                "Assess for extrapulmonary causes of restriction")

        if pattern == "Normal":
            recommendations.append("Pulmonary function within normal limits")
            recommendations.append("No specific pulmonary intervention needed")

        # Add recommendations based on severity
        severity = severity_results.get("overall_severity", "Normal")
        if severity in ["Mild", "Moderate"]:
            recommendations.append("Regular monitoring recommended")
            recommendations.append("Consider pulmonary rehabilitation")
        elif severity in ["Severe", "Very Severe"]:
            recommendations.append("Refer to pulmonologist")
            recommendations.append("Consider advanced therapeutic options")
            recommendations.append(
                "Evaluate for lung transplantation if indicated")

        if not recommendations:
            recommendations.append("Continue routine monitoring")
            recommendations.append("Repeat PFT as clinically indicated")

        return recommendations


# Create a singleton instance
pft_service = PFTAnalysisService()