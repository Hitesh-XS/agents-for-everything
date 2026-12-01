
# Changelog

## 0.1.0
- Add structured schemas for network alerts, KPI measurements, and analysis results.
- Implement a composite workflow using the existing DevOps Alert Triager and Data Anomaly Detector agents.
- Delegate alert analysis and KPI anomaly detection through typed agent contracts.
- Add deterministic incident priority classification and read-only investigation recommendations.
- Preserve original alert details and delegated KPI anomaly results in the output.
- Require human review when alerts or KPI anomalies need attention.
- Add ten evaluation cases covering alert severity, KPI anomalies, and normal measurements.
- Document composite orchestration, delegated agent responsibilities, and safety boundaries.
