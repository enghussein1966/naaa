"""
Oximetry and Ventilator Data Analysis Service
Handles time-series processing and anomaly detection for 
respiratory monitoring.
"""


import logging
from typing import Dict, Any, List, Tuple
from datetime import datetime
import statistics

# Configure logger
logger = logging.getLogger(__name__)


class OximetryAnalysisService:
    """Service for analyzing oximetry and ventilator data"""

    def __init__(self):
        """Initialize the oximetry analysis service"""
        pass

    def analyze_oximetry_data(
            self, spo2_values: List[float], 
            respiratory_rate: List[float],
            blood_pressure: List[Tuple[float, float]],
            timestamps: List[datetime]) -> Dict[str, Any]:
        """
        Analyze oximetry data for anomaly detection and trend analysis.

        Args:
            spo2_values: List of SpO2 readings
            respiratory_rate: List of respiratory rate readings
            blood_pressure: List of (systolic, diastolic) blood 
                            pressure readings
            timestamps: List of timestamps for each reading

        Returns:
            Dict containing analysis results
        """
        try:
            # Calculate basic statistics
            spo2_stats = self._calculate_spo2_statistics(spo2_values)
            resp_rate_stats = self._calculate_respiratory_rate_statistics(
                respiratory_rate)
            bp_stats = self._calculate_blood_pressure_statistics(
                blood_pressure)

            # Detect anomalies
            spo2_anomalies = self._detect_spo2_anomalies(
                spo2_values, timestamps)
            resp_anomalies = self._detect_respiratory_rate_anomalies(
                respiratory_rate, timestamps)
            bp_anomalies = self._detect_blood_pressure_anomalies(
                blood_pressure, timestamps)

            # Trend analysis
            spo2_trend = self._analyze_spo2_trend(spo2_values, timestamps)
            resp_trend = self._analyze_respiratory_rate_trend(
                respiratory_rate, timestamps)

            # Generate alerts
            alerts = self._generate_alerts(
                spo2_anomalies, resp_anomalies, bp_anomalies)

            # Generate recommendations
            recommendations = self._generate_recommendations(
                spo2_stats, resp_rate_stats, bp_stats)

            results = {
                "spo2_analysis": spo2_stats,
                "respiratory_rate_analysis": resp_rate_stats,
                "blood_pressure_analysis": bp_stats,
                "anomalies": {
                    "spo2_anomalies": spo2_anomalies,
                    "respiratory_rate_anomalies": resp_anomalies,
                    "blood_pressure_anomalies": bp_anomalies
                },
                "trends": {
                    "spo2_trend": spo2_trend,
                    "respiratory_rate_trend": resp_trend
                },
                "alerts": alerts,
                "recommendations": recommendations,
                "timestamp": datetime.utcnow().isoformat()
            }

            logger.info(
                f"Oximetry analysis completed for {len(spo2_values)} readings")
            return results

        except Exception as e:
            logger.error(f"Error in oximetry analysis: {str(e)}")
            raise

    def _calculate_spo2_statistics(
            self, spo2_values: List[float]) -> Dict[str, Any]:
        """
        Calculate statistics for SpO2 values.

        Args:
            spo2_values: List of SpO2 readings

        Returns:
            Dict containing SpO2 statistics
        """
        if not spo2_values:
            return {}

        std_dev = statistics.stdev(spo2_values) if len(spo2_values) > 1 else 0

        return {
            "mean": statistics.mean(spo2_values),
            "median": statistics.median(spo2_values),
            "min": min(spo2_values),
            "max": max(spo2_values),
            "std_dev": std_dev,
            "count": len(spo2_values),
            "below_90_percent": sum(1 for val in spo2_values if val < 90),
            "below_85_percent": sum(1 for val in spo2_values if val < 85)
        }

    def _calculate_respiratory_rate_statistics(
            self, respiratory_rate: List[float]) -> Dict[str, Any]:
        """
        Calculate statistics for respiratory rate values.

        Args:
            respiratory_rate: List of respiratory rate readings

        Returns:
            Dict containing respiratory rate statistics
        """
        if not respiratory_rate:
            return {}

        std_dev = (
            statistics.stdev(respiratory_rate) 
            if len(respiratory_rate) > 1 else 0)

        return {
            "mean": statistics.mean(respiratory_rate),
            "median": statistics.median(respiratory_rate),
            "min": min(respiratory_rate),
            "max": max(respiratory_rate),
            "std_dev": std_dev,
            "count": len(respiratory_rate),
            "above_20_bpm": sum(1 for val in respiratory_rate if val > 20),
            "above_30_bpm": sum(1 for val in respiratory_rate if val > 30)
        }

    def _calculate_blood_pressure_statistics(
            self, blood_pressure: List[Tuple[float, float]]
            ) -> Dict[str, Any]:
        """
        Calculate statistics for blood pressure values.

        Args:
            blood_pressure: List of (systolic, diastolic) blood 
                            pressure readings

        Returns:
            Dict containing blood pressure statistics
        """
        if not blood_pressure:
            return {}

        systolic_values = [bp[0] for bp in blood_pressure]
        diastolic_values = [bp[1] for bp in blood_pressure]

        systolic_std = (
            statistics.stdev(systolic_values) 
            if len(systolic_values) > 1 else 0)
        diastolic_std = (
            statistics.stdev(diastolic_values) 
            if len(diastolic_values) > 1 else 0)

        return {
            "systolic": {
                "mean": statistics.mean(systolic_values),
                "median": statistics.median(systolic_values),
                "min": min(systolic_values),
                "max": max(systolic_values),
                "std_dev": systolic_std,
                "above_140": sum(1 for val in systolic_values if val > 140),
                "below_90": sum(1 for val in systolic_values if val < 90)
            },
            "diastolic": {
                "mean": statistics.mean(diastolic_values),
                "median": statistics.median(diastolic_values),
                "min": min(diastolic_values),
                "max": max(diastolic_values),
                "std_dev": diastolic_std,
                "above_90": sum(1 for val in diastolic_values if val > 90),
                "below_60": sum(1 for val in diastolic_values if val < 60)
            }
        }

    def _detect_spo2_anomalies(
            self, spo2_values: List[float], 
            timestamps: List[datetime]) -> List[Dict[str, Any]]:
        """
        Detect anomalies in SpO2 values using statistical methods.

        Args:
            spo2_values: List of SpO2 readings
            timestamps: List of timestamps

        Returns:
            List of detected anomalies
        """
        if len(spo2_values) < 2:
            return []

        anomalies = []
        mean_spo2 = statistics.mean(spo2_values)
        std_spo2 = statistics.stdev(spo2_values) if len(spo2_values) > 1 else 0

        # Isolation Forest approach (simplified)
        for i, spo2 in enumerate(spo2_values):
            # Statistical anomaly detection
            if std_spo2 > 0 and abs(spo2 - mean_spo2) > 2 * std_spo2:
                anomalies.append({
                    "type": "statistical_anomaly",
                    "value": spo2,
                    "timestamp": (
                        timestamps[i] if i < len(timestamps) else None),
                    "severity": "high"
                })

            # Clinical threshold anomalies
            if spo2 < 85:
                anomalies.append({
                    "type": "critical_hypoxemia",
                    "value": spo2,
                    "timestamp": (
                        timestamps[i] if i < len(timestamps) else None),
                    "severity": "critical"
                })
            elif spo2 < 90:
                anomalies.append({
                    "type": "hypoxemia",
                    "value": spo2,
                    "timestamp": (
                        timestamps[i] if i < len(timestamps) else None),
                    "severity": "high"
                })

        return anomalies

    def _detect_respiratory_rate_anomalies(
            self, respiratory_rate: List[float], 
            timestamps: List[datetime]) -> List[Dict[str, Any]]:
        """
        Detect anomalies in respiratory rate values.

        Args:
            respiratory_rate: List of respiratory rate readings
            timestamps: List of timestamps

        Returns:
            List of detected anomalies
        """
        anomalies = []

        for i, rate in enumerate(respiratory_rate):
            if rate > 30:
                anomalies.append({
                    "type": "tachypnea_severe",
                    "value": rate,
                    "timestamp": (
                        timestamps[i] if i < len(timestamps) else None),
                    "severity": "critical"
                })
            elif rate > 20:
                anomalies.append({
                    "type": "tachypnea",
                    "value": rate,
                    "timestamp": (
                        timestamps[i] if i < len(timestamps) else None),
                    "severity": "moderate"
                })
            elif rate < 8:
                anomalies.append({
                    "type": "bradypnea",
                    "value": rate,
                    "timestamp": (
                        timestamps[i] if i < len(timestamps) else None),
                    "severity": "high"
                })

        return anomalies

    def _detect_blood_pressure_anomalies(
            self, blood_pressure: List[Tuple[float, float]], 
            timestamps: List[datetime]) -> List[Dict[str, Any]]:
        """
        Detect anomalies in blood pressure values.

        Args:
            blood_pressure: List of (systolic, diastolic) blood 
                            pressure readings
            timestamps: List of timestamps

        Returns:
            List of detected anomalies
        """
        anomalies = []

        for i, (systolic, diastolic) in enumerate(blood_pressure):
            # Hypertensive crisis
            if systolic > 180 or diastolic > 120:
                anomalies.append({
                    "type": "hypertensive_crisis",
                    "value": (systolic, diastolic),
                    "timestamp": (
                        timestamps[i] if i < len(timestamps) else None),
                    "severity": "critical"
                })
            # Hypertension
            elif systolic > 140 or diastolic > 90:
                anomalies.append({
                    "type": "hypertension",
                    "value": (systolic, diastolic),
                    "timestamp": (
                        timestamps[i] if i < len(timestamps) else None),
                    "severity": "moderate"
                })
            # Hypotension
            elif systolic < 90 or diastolic < 60:
                anomalies.append({
                    "type": "hypotension",
                    "value": (systolic, diastolic),
                    "timestamp": (
                        timestamps[i] if i < len(timestamps) else None),
                    "severity": "high"
                })

        return anomalies

    def _analyze_spo2_trend(
            self, spo2_values: List[float], 
            timestamps: List[datetime]) -> Dict[str, Any]:
        """
        Analyze trends in SpO2 values.

        Args:
            spo2_values: List of SpO2 readings
            timestamps: List of timestamps

        Returns:
            Dict containing trend analysis
        """
        if len(spo2_values) < 2:
            return {"trend": "insufficient_data"}

        # Simple linear trend analysis
        first_half = spo2_values[:len(spo2_values)//2]
        second_half = spo2_values[len(spo2_values)//2:]

        first_mean = statistics.mean(first_half) if first_half else 0
        second_mean = statistics.mean(second_half) if second_half else 0

        if second_mean - first_mean > 2:
            trend = "improving"
        elif second_mean - first_mean < -2:
            trend = "deteriorating"
        else:
            trend = "stable"

        return {
            "trend": trend,
            "change": second_mean - first_mean,
            "first_half_mean": first_mean,
            "second_half_mean": second_mean
        }

    def _analyze_respiratory_rate_trend(
            self, respiratory_rate: List[float], 
            timestamps: List[datetime]) -> Dict[str, Any]:
        """
        Analyze trends in respiratory rate values.

        Args:
            respiratory_rate: List of respiratory rate readings
            timestamps: List of timestamps

        Returns:
            Dict containing trend analysis
        """
        if len(respiratory_rate) < 2:
            return {"trend": "insufficient_data"}

        # Simple linear trend analysis
        first_half = respiratory_rate[:len(respiratory_rate)//2]
        second_half = respiratory_rate[len(respiratory_rate)//2:]

        first_mean = statistics.mean(first_half) if first_half else 0
        second_mean = statistics.mean(second_half) if second_half else 0

        if second_mean - first_mean > 2:
            trend = "increasing"
        elif second_mean - first_mean < -2:
            trend = "decreasing"
        else:
            trend = "stable"

        return {
            "trend": trend,
            "change": second_mean - first_mean,
            "first_half_mean": first_mean,
            "second_half_mean": second_mean
        }

    def _generate_alerts(
            self, spo2_anomalies: List[Dict[str, Any]], 
            resp_anomalies: List[Dict[str, Any]],
            bp_anomalies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Generate clinical alerts based on detected anomalies.

        Args:
            spo2_anomalies: List of SpO2 anomalies
            resp_anomalies: List of respiratory rate anomalies
            bp_anomalies: List of blood pressure anomalies

        Returns:
            List of clinical alerts
        """
        alerts = []

        # Critical SpO2 alerts
        critical_spo2 = [
            a for a in spo2_anomalies if a.get("severity") == "critical"]
        if critical_spo2:
            alerts.append({
                "type": "critical_hypoxemia_alert",
                "message": (
                    f"Critical hypoxemia detected in {len(critical_spo2)} "
                    f"readings"),
                "severity": "critical",
                "recommendation": (
                    "Immediate oxygen therapy and clinical intervention "
                    "required")
            })

        # High severity SpO2 alerts
        high_spo2 = [a for a in spo2_anomalies if a.get("severity") == "high"]
        if high_spo2:
            alerts.append({
                "type": "hypoxemia_alert",
                "message": f"Hypoxemia detected in {len(high_spo2)} readings",
                "severity": "high",
                "recommendation": (
                    "Initiate oxygen therapy and monitor closely")
            })

        # Respiratory rate alerts
        critical_resp = [
            a for a in resp_anomalies if a.get("severity") == "critical"]
        if critical_resp:
            alerts.append({
                "type": "severe_tachypnea_alert",
                "message": (
                    f"Severe tachypnea detected in {len(critical_resp)} "
                    f"readings"),
                "severity": "critical",
                "recommendation": (
                    "Evaluate for respiratory distress and consider "
                    "intervention")
            })

        # Blood pressure alerts
        critical_bp = [
            a for a in bp_anomalies if a.get("severity") == "critical"]
        if critical_bp:
            alerts.append({
                "type": "hypertensive_crisis_alert",
                "message": (
                    f"Hypertensive crisis detected in {len(critical_bp)} "
                    f"readings"),
                "severity": "critical",
                "recommendation": (
                    "Immediate cardiovascular evaluation required")
            })

        return alerts

    def _generate_recommendations(
            self, spo2_stats: Dict[str, Any], 
            resp_rate_stats: Dict[str, Any],
            bp_stats: Dict[str, Any]) -> List[str]:
        """
        Generate clinical recommendations based on statistical analysis.

        Args:
            spo2_stats: SpO2 statistics
            resp_rate_stats: Respiratory rate statistics
            bp_stats: Blood pressure statistics

        Returns:
            List of clinical recommendations
        """
        recommendations = []

        # SpO2 recommendations
        if spo2_stats.get("below_85_percent", 0) > 0:
            recommendations.append(
                "Initiate high-flow oxygen therapy immediately")
        elif spo2_stats.get("below_90_percent", 0) > 0:
            recommendations.append(
                "Initiate oxygen therapy and monitor SpO2 closely")

        if spo2_stats.get("std_dev", 0) > 5:
            recommendations.append(
                "SpO2 variability high - assess for respiratory instability")

        # Respiratory rate recommendations
        if resp_rate_stats.get("above_30_bpm", 0) > 0:
            recommendations.append(
                "Severe tachypnea present - evaluate for respiratory distress")
        elif resp_rate_stats.get("above_20_bpm", 0) > 0:
            recommendations.append(
                "Tachypnea present - monitor respiratory status closely")

        # Blood pressure recommendations
        systolic_stats = bp_stats.get("systolic", {})
        diastolic_stats = bp_stats.get("diastolic", {})

        # Check for hypertension
        has_hypertension = (
            systolic_stats.get("above_140", 0) > 0 or 
            diastolic_stats.get("above_90", 0) > 0)
        if has_hypertension:
            recommendations.append(
                "Hypertension present - consider antihypertensive therapy")

        # Check for hypotension
        has_hypotension = (
            systolic_stats.get("below_90", 0) > 0 or 
            diastolic_stats.get("below_60", 0) > 0)
        if has_hypotension:
            recommendations.append(
                "Hypotension present - assess volume status and consider "
                "intervention")

        if not recommendations:
            recommendations.append(
                "Vital signs within acceptable ranges - continue routine "
                "monitoring")

        return recommendations


# Create a singleton instance
oximetry_service = OximetryAnalysisService()