
"""Composite implementation for telecom/network-ops-assistant."""

from __future__ import annotations

import json
from typing import Any

from agents_for_everything.runner import (
    AgentExecutionHelper,
    BaseAgentImplementation,
)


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
    """Delegate each KPI time series to the shared Anomaly Detector."""

    results = []

    for metric, raw_values in sorted(kpis.items()):
        values = [float(value) for value in raw_values]

        worker_result = runner.call_agent(
            "data/anomaly-detector",
            {"series": values},
        )

        results.append(
            {
                "metric": metric,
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

        # Delegate alert triage to the existing DevOps agent.
        alert_triage = triage_alerts(
            alerts,
            runner,
            context,
        )

        # Delegate each KPI series to the existing data agent.
        kpi_anomalies = analyse_kpis(kpis, runner)

        has_kpi_anomalies = any(
            item["has_anomalies"]
            for item in kpi_anomalies
        )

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

        if alerts:
            recommendations.append(
                "Review the Alert Triager findings alongside recent "
                "network changes and service reports."
            )

        if not alerts and not has_kpi_anomalies:
            recommendations.append(
                "No significant issue was identified in the supplied data. "
                "Continue routine monitoring."
            )

        network = context.get("network")

        summary = (
            f"Analysed {len(alerts)} alert(s) and "
            f"{len(kpi_anomalies)} KPI metric(s). "
            f"Overall priority: {priority}."
        )

        if network:
            summary += f" Network context: {network}."

        if has_kpi_anomalies:
            summary += " One or more KPI metrics contain anomalous measurements."

        if not alerts and not has_kpi_anomalies:
            summary += " No alerts or KPI anomalies were detected."

        return {
            "result": summary,
            "priority": priority,
            "alert_triage": alert_triage,
            "kpi_anomalies": kpi_anomalies,
            "recommendations": recommendations,
            "requires_human_review": bool(alerts) or has_kpi_anomalies,
        }
