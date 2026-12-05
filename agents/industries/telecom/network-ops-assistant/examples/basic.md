# Network Ops Assistant - Basic Usage

The Network Ops Assistant analyses network alerts and Key Performance Indicator (KPI) measurements to identify potential incidents, prioritise their impact, and recommend investigation steps.

The agent operates in read-only mode. It does not execute network commands or modify infrastructure.

## Example input

This example contains a high-severity packet-loss alert and KPI measurements from a mobile data network.

```json
{
  "alerts": [
    {
      "id": "ALERT-1001",
      "severity": "high",
      "service": "Mobile Data",
      "region": "Mumbai",
      "description": "Packet loss increased significantly across the mobile data network.",
      "timestamp": "2026-11-30T10:30:00Z"
    }
  ],
  "kpis": {
    "packet_loss_pct": [0.2, 0.3, 0.4, 8.5, 9.1],
    "latency_ms": [35, 36, 37, 85, 92],
    "throughput_mbps": [120, 118, 121, 80, 75]
  },
  "context": {
    "network": "4G",
    "time_window": "Last 30 minutes"
  }
}
```

## Expected analysis

The agent should:

1. Prioritise the supplied high-severity alert.
2. Identify unusual KPI measurements using a mean and standard deviation-based threshold.
3. Summarise the alert and KPI findings.
4. Recommend investigation steps without claiming a confirmed root cause.
5. Request human review because an alert requires operator attention.

## Safety boundaries

- Analysis is limited to the supplied input.
- No network configuration or infrastructure changes are performed.
- Recommendations are intended for qualified network operations personnel.
- The agent does not claim that an incident has been resolved.