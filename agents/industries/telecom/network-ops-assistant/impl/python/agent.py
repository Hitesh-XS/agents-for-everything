"""Composite implementation for telecom/network-ops-assistant."""

from __future__ import annotations

import json
from typing import Any

from agents_for_everything.runner import (
    AgentExecutionHelper,
    BaseAgentImplementation,
)


MINIMUM_KPI_SAMPLES = 3

SEVERITY_RANK = {
    "critical": 4,
    "high": 3,
    "medium": 2,
    "low": 1,
    "unknown": 0,
}


def triage_alerts(
    alerts: list[dict[str, Any]],
    runner: AgentExecutionHelper,
    context: dict[str, Any],
) -> dict[str, Any] | None:
    """Delegate alert analysis to the shared Alert Triager."""

    if not alerts:
        return None

    worker_result = runner.call_agent(
        "devops/alert-triager",
        {
            "input": json.dumps(alerts, ensure_ascii=False),
            "context": context,
        },
    )

    return {
        "total_alerts": len(alerts),
        "triage_result": worker_result.get("result", ""),
        "status": worker_result.get("status", "unknown"),
        "confidence": worker_result.get("confidence"),
        "alerts": alerts,
    }


def analyse_kpis(
    kpis: dict[str, list[float]],
    runner: AgentExecutionHelper,
) -> list[dict[str, Any]]:
    """Analyse sufficiently sampled KPI series using the shared worker."""

    results = []

    for metric, raw_values in sorted(kpis.items()):
        values = [float(value) for value in raw_values]
        sample_count = len(values)

        if sample_count < MINIMUM_KPI_SAMPLES:
            results.append(
                {
                    "metric": metric,
                    "status": "insufficient",
                    "sample_count": sample_count,
                    "minimum_required": MINIMUM_KPI_SAMPLES,
                    "has_anomalies": False,
                    "anomaly_indices": [],
                }
            )
            continue

        worker_result = runner.call_agent(
            "data/anomaly-detector",
            {"series": values},
        )

        results.append(
            {
                "metric": metric,
                "status": "analyzed",
                "sample_count": sample_count,
                "minimum_required": MINIMUM_KPI_SAMPLES,
                "has_anomalies": worker_result["has_anomalies"],
                "anomaly_indices": worker_result["anomaly_indices"],
            }
        )

    return results


class AgentImpl(BaseAgentImplementation):

    def run(
        self,
        input_data: dict[str, Any],
        runner: AgentExecutionHelper,
    ) -> dict[str, Any]:

        alerts = [
            {
                **alert,
                "severity": str(alert.get("severity", "unknown")).strip().lower(),
            }
            for alert in input_data["alerts"]
        ]
        kpis = input_data["kpis"]
        context = input_data.get("context", {})

        alert_triage = triage_alerts(
            alerts,
            runner,
            context,
        )

        kpi_anomalies = analyse_kpis(kpis, runner)

        insufficient_metrics = [
            item["metric"]
            for item in kpi_anomalies
            if item["status"] == "insufficient"
        ]

        has_insufficient_telemetry = bool(insufficient_metrics)

        has_kpi_anomalies = any(
            item["has_anomalies"]
            for item in kpi_anomalies
        )

        if not kpis:
            kpi_data_status = "not_provided"
        elif has_insufficient_telemetry:
            kpi_data_status = "insufficient"
        else:
            kpi_data_status = "analyzed"

        highest_rank = max(
            (
                SEVERITY_RANK.get(alert["severity"], 0)
                for alert in alerts
            ),
            default=0,
        )

        if highest_rank == 4:
            priority = "critical"
        elif highest_rank == 3:
            priority = "high"
        elif highest_rank == 2:
            priority = "medium"
        elif has_kpi_anomalies:
            priority = "medium"
        elif highest_rank == 1:
            priority = "low"
        else:
            priority = "unknown"

        recommendations = []

        if priority == "critical":
            recommendations.append(
                "Escalate immediately to the network operations incident lead."
            )

        if priority in ("critical", "high"):
            recommendations.append(
                "Review the affected service and region for related incidents."
            )

        if has_kpi_anomalies:
            recommendations.append(
                "Inspect anomalous KPI measurements and compare them "
                "with the corresponding historical baseline."
            )

        if has_insufficient_telemetry:
            recommendations.append(
                "Collect additional KPI measurements for "
                f"{', '.join(insufficient_metrics)}. At least "
                f"{MINIMUM_KPI_SAMPLES} chronological measurements are "
                "required before anomaly detection can be performed."
            )

        if alerts:
            recommendations.append(
                "Review the Alert Triager findings alongside recent "
                "network changes and service reports."
            )

        if not alerts and not has_kpi_anomalies and not has_insufficient_telemetry:
            if kpi_data_status == "not_provided":
                recommendations.append(
                    "No alerts or KPI measurements were supplied. "
                    "Provide telemetry before assessing network health."
                )
            else:
                recommendations.append(
                    "No significant issue was identified in the supplied data. "
                    "Continue routine monitoring."
                )

        network = context.get("network")

        summary = (
            f"Analysed {len(alerts)} alert(s) and "
            f"{len(kpi_anomalies)} KPI metric(s). "
            f"KPI data status: {kpi_data_status}. "
            f"Overall priority: {priority}."
        )

        if network:
            summary += f" Network context: {network}."

        if has_kpi_anomalies:
            summary += " One or more KPI metrics contain anomalous measurements."

        if has_insufficient_telemetry:
            summary += (
                " Insufficient measurements were supplied for: "
                f"{', '.join(insufficient_metrics)}."
            )

        if not alerts and not has_kpi_anomalies and not has_insufficient_telemetry:
            if kpi_data_status == "analyzed":
                summary += " No alerts or KPI anomalies were detected."
            elif kpi_data_status == "not_provided":
                summary += " No alerts or KPI measurements were provided."

        return {
            "result": summary,
            "priority": priority,
            "alert_triage": alert_triage,
            "kpi_data_status": kpi_data_status,
            "kpi_anomalies": kpi_anomalies,
            "recommendations": recommendations,
            "requires_human_review": (
                bool(alerts)
                or has_kpi_anomalies
                or has_insufficient_telemetry
                or kpi_data_status == "not_provided"
            ),
        }