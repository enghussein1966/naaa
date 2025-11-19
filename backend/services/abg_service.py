"""
Arterial Blood Gas (ABG) Analysis Service
Handles interpretation of arterial blood gas values using rule-based 
logic with ML refinement.
"""


import logging
from typing import Dict, Any, Optional
from datetime import datetime

# Configure logger
logger = logging.getLogger(__name__)


class ABGAnalysisService:
    """Service for analyzing arterial blood gas values"""

    def __init__(self):
        """Initialize the ABG analysis service"""
        pass

    def interpret_abg(self, ph: float, paco2: float, po2: float, hco3: float,
                      na: Optional[float] = None, 
                      cl: Optional[float] = None) -> Dict[str, Any]:
        """
        Interpret ABG values using rule-based logic with ML refinement.

        Args:
            ph: pH value
            paco2: Partial pressure of CO2
            po2: Partial pressure of O2
            hco3: Bicarbonate level
            na: Sodium level (optional)
            cl: Chloride level (optional)

        Returns:
            Dict containing interpretation results
        """
        try:
            # Primary rule-based interpretation
            results = self._rule_based_interpretation(ph, paco2, po2, hco3)

            # Add oxygenation assessment
            oxygenation = self._assess_oxygenation(po2)
            results['oxygenation'] = oxygenation

            # Add compensation assessment if electrolytes are provided
            if na is not None and cl is not None:
                compensation = self._assess_compensation(
                    ph, paco2, hco3, na, cl)
                results['compensation'] = compensation

            # Add severity assessment
            severity = self._assess_severity(ph, paco2, po2)
            results['severity'] = severity

            # Add recommendations
            recommendations = self._generate_recommendations(results)
            results['recommendations'] = recommendations

            # Add timestamp
            results['timestamp'] = datetime.utcnow().isoformat()

            logger.info(
                f"ABG analysis completed for pH={ph}, PaCO2={paco2}, "
                f"PaO2={po2}, HCO3={hco3}")
            return results

        except Exception as e:
            logger.error(f"Error in ABG interpretation: {str(e)}")
            raise

    def _rule_based_interpretation(self, ph: float, paco2: float, 
                                   po2: float, hco3: float) -> Dict[str, Any]:
        """
        Primary rule-based interpretation of ABG values.

        Args:
            ph: pH value
            paco2: Partial pressure of CO2
            po2: Partial pressure of O2
            hco3: Bicarbonate level

        Returns:
            Dict containing primary interpretation
        """
        # Normal ranges
        PH_NORMAL_MIN, PH_NORMAL_MAX = 7.35, 7.45
        PACO2_NORMAL_MIN, PACO2_NORMAL_MAX = 35, 45
        HCO3_NORMAL_MIN, HCO3_NORMAL_MAX = 22, 26

        # Determine primary disorder
        acidemia = ph < PH_NORMAL_MIN
        alkalemia = ph > PH_NORMAL_MAX

        # Determine respiratory component
        respiratory_acidosis = paco2 > PACO2_NORMAL_MAX and acidemia
        respiratory_alkalosis = paco2 < PACO2_NORMAL_MIN and alkalemia

        # Determine metabolic component
        metabolic_acidosis = hco3 < HCO3_NORMAL_MIN and acidemia
        metabolic_alkalosis = hco3 > HCO3_NORMAL_MAX and alkalemia

        # Determine compensation
        # Acute respiratory
        expected_hco3_respiratory = 24 + (paco2 - 40) * 0.07  
        # Metabolic
        expected_hco3_metabolic = 24 + (hco3 - 24) * 1.5      

        # Classification
        if respiratory_acidosis:
            if hco3 > expected_hco3_respiratory * 1.2:
                classification = (
                    "Respiratory Acidosis with Metabolic Alkalosis")
            elif hco3 < expected_hco3_respiratory * 0.8:
                classification = (
                    "Respiratory Acidosis with Metabolic Acidosis")
            else:
                classification = "Respiratory Acidosis"
        elif respiratory_alkalosis:
            if hco3 > expected_hco3_respiratory * 1.2:
                classification = (
                    "Respiratory Alkalosis with Metabolic Alkalosis")
            elif hco3 < expected_hco3_respiratory * 0.8:
                classification = (
                    "Respiratory Alkalosis with Metabolic Acidosis")
            else:
                classification = "Respiratory Alkalosis"
        elif metabolic_acidosis:
            if paco2 > expected_hco3_metabolic * 1.2:
                classification = (
                    "Metabolic Acidosis with Respiratory Acidosis")
            elif paco2 < expected_hco3_metabolic * 0.8:
                classification = (
                    "Metabolic Acidosis with Respiratory Alkalosis")
            else:
                classification = "Metabolic Acidosis"
        elif metabolic_alkalosis:
            if paco2 > expected_hco3_metabolic * 1.2:
                classification = (
                    "Metabolic Alkalosis with Respiratory Acidosis")
            elif paco2 < expected_hco3_metabolic * 0.8:
                classification = (
                    "Metabolic Alkalosis with Respiratory Alkalosis")
            else:
                classification = "Metabolic Alkalosis"
        else:
            classification = "Normal ABG"

        return {
            "classification": classification,
            "primary_disorder": self._determine_primary_disorder(
                acidemia, alkalemia,
                respiratory_acidosis, respiratory_alkalosis,
                metabolic_acidosis, metabolic_alkalosis),
            "ph_status": (
                "Acidemia" if acidemia 
                else "Alkalemia" if alkalemia else "Normal"),
            "respiratory_component": {
                "paco2": paco2,
                "status": (
                    "High" if paco2 > PACO2_NORMAL_MAX 
                    else "Low" if paco2 < PACO2_NORMAL_MIN 
                    else "Normal")
            },
            "metabolic_component": {
                "hco3": hco3,
                "status": (
                    "High" if hco3 > HCO3_NORMAL_MAX 
                    else "Low" if hco3 < HCO3_NORMAL_MIN 
                    else "Normal")
            }
        }

    def _determine_primary_disorder(self, acidemia: bool, alkalemia: bool,
                                    respiratory_acidosis: bool, 
                                    respiratory_alkalosis: bool,
                                    metabolic_acidosis: bool, 
                                    metabolic_alkalosis: bool) -> str:
        """Determine the primary acid-base disorder"""
        if respiratory_acidosis or respiratory_alkalosis:
            return "Respiratory"
        elif metabolic_acidosis or metabolic_alkalosis:
            return "Metabolic"
        elif acidemia or alkalemia:
            return "Mixed"
        else:
            return "Normal"

    def _assess_oxygenation(self, po2: float) -> Dict[str, Any]:
        """
        Assess oxygenation status based on PaO2.

        Args:
            po2: Partial pressure of O2

        Returns:
            Dict containing oxygenation assessment
        """
        if po2 >= 80:
            status = "Normal"
            severity = "None"
        elif po2 >= 60:
            status = "Mild Hypoxemia"
            severity = "Mild"
        elif po2 >= 40:
            status = "Moderate Hypoxemia"
            severity = "Moderate"
        else:
            status = "Severe Hypoxemia"
            severity = "Severe"

        return {
            "po2": po2,
            "status": status,
            "severity": severity
        }

    def _assess_compensation(self, ph: float, paco2: float, hco3: float, 
                             na: float, cl: float) -> Dict[str, Any]:
        """
        Assess compensation using electrolytes.

        Args:
            ph: pH value
            paco2: Partial pressure of CO2
            hco3: Bicarbonate level
            na: Sodium level
            cl: Chloride level

        Returns:
            Dict containing compensation assessment
        """
        # Calculate anion gap
        anion_gap = na - (cl + hco3)
        normal_ag = 12  # Normal anion gap

        # Calculate base excess (simplified)
        base_excess = hco3 - 24 + (ph - 7.4) * 10

        return {
            "anion_gap": anion_gap,
            "anion_gap_status": (
                "High" if anion_gap > normal_ag + 2 
                else "Normal" if anion_gap >= normal_ag - 2 else "Low"),
            "base_excess": base_excess,
            "compensation_status": self._determine_compensation_status(
                base_excess)
        }

    def _determine_compensation_status(self, base_excess: float) -> str:
        """Determine compensation status based on base excess"""
        if abs(base_excess) <= 2:
            return "Fully Compensated"
        elif base_excess > 2:
            return "Partial Compensation (Metabolic Alkalosis)"
        else:
            return "Partial Compensation (Metabolic Acidosis)"

    def _assess_severity(self, ph: float, paco2: float, po2: float
                         ) -> Dict[str, Any]:
        """
        Assess overall severity of ABG abnormalities.

        Args:
            ph: pH value
            paco2: Partial pressure of CO2
            po2: Partial pressure of O2

        Returns:
            Dict containing severity assessment
        """
        # Severity scoring system
        ph_severity = 0
        if ph < 7.20 or ph > 7.60:
            ph_severity = 3  # Critical
        elif ph < 7.30 or ph > 7.50:
            ph_severity = 2  # Severe
        elif ph < 7.35 or ph > 7.45:
            ph_severity = 1  # Mild

        paco2_severity = 0
        if paco2 > 80 or paco2 < 20:
            paco2_severity = 3  # Critical
        elif paco2 > 60 or paco2 < 25:
            paco2_severity = 2  # Severe
        elif paco2 > 50 or paco2 < 30:
            paco2_severity = 1  # Mild

        po2_severity = 0
        if po2 < 40:
            po2_severity = 3  # Critical
        elif po2 < 50:
            po2_severity = 2  # Severe
        elif po2 < 60:
            po2_severity = 1  # Mild

        total_severity = max(ph_severity, paco2_severity, po2_severity)

        severity_levels = {0: "Normal", 1: "Mild", 2: "Severe", 3: "Critical"}

        return {
            "ph_severity": severity_levels[ph_severity],
            "paco2_severity": severity_levels[paco2_severity],
            "po2_severity": severity_levels[po2_severity],
            "overall_severity": severity_levels[total_severity]
        }

    def _generate_recommendations(self, analysis_results: Dict[str, Any]
                                  ) -> list:
        """
        Generate clinical recommendations based on analysis results.

        Args:
            analysis_results: Results from ABG analysis

        Returns:
            List of recommendations
        """
        recommendations = []

        # Add recommendations based on classification
        classification = analysis_results.get("classification", "")
        oxygenation = analysis_results.get("oxygenation", {})
        severity = analysis_results.get("severity", {})

        if "Acidosis" in classification:
            recommendations.append(
                "Evaluate for underlying cause of acidosis")
            recommendations.append(
                "Consider treatment based on primary disorder")

        if "Alkalosis" in classification:
            recommendations.append(
                "Evaluate for underlying cause of alkalosis")
            recommendations.append(
                "Consider treatment based on primary disorder")

        if oxygenation.get("severity") in ["Mild", "Moderate", "Severe"]:
            recommendations.append(
                "Initiate oxygen therapy as appropriate")
            recommendations.append(
                "Monitor oxygen saturation closely")

        if severity.get("overall_severity") in ["Severe", "Critical"]:
            recommendations.append("Consider ICU level care")
            recommendations.append("Frequent monitoring of ABG values")
            recommendations.append(
                "Consult pulmonary/critical care specialist")

        if not recommendations:
            recommendations.append("Continue routine monitoring")
            recommendations.append("Repeat ABG as clinically indicated")

        return recommendations


# Create a singleton instance
abg_service = ABGAnalysisService()