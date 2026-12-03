<!-- afe:begin-generated (scripts/build_readmes.py) — edit the manifest, not this block -->

[🏠 Agents for Everything](../../../../README.md) › [📖 Catalog](../../../../CATALOG.md) › [📡 Telecom](../README.md) › **Network Ops Assistant**

# 📡 Network Ops Assistant

![id: telecom/network-ops-assistant](https://img.shields.io/badge/id-telecom%2Fnetwork--ops--assistant-0f172a?style=flat-square) ![maturity: prototype](https://img.shields.io/badge/maturity-prototype-f59e0b?style=flat-square) ![priority: P1](https://img.shields.io/badge/priority-P1-8b5cf6?style=flat-square) ![tier: composite](https://img.shields.io/badge/tier-composite-0d9488?style=flat-square) ![safety: S1](https://img.shields.io/badge/safety-S1-65a30d?style=flat-square) ![autonomy: L1](https://img.shields.io/badge/autonomy-L1-475569?style=flat-square) ![version: 0.1.0](https://img.shields.io/badge/version-0.1.0-64748b?style=flat-square)

> Orchestrates alert triage and KPI anomaly detection to prioritise telecom incidents and recommend read-only investigation steps.

Coordinates reusable alert-triage and anomaly-detection agents to analyse network alerts and KPI measurements without modifying network infrastructure.

| | |
|---|---|
| **Pattern** | `augmented-llm` |
| **Runtime** | interactive · memory: `none` |
| **Languages** | `en` |
| **Tags** | `telecom` `network-operations` `incident-triage` |

## 🚀 Quick start

```bash
afe add telecom/network-ops-assistant          # copy this agent (and the agents it uses) into ./agents
afe info telecom/network-ops-assistant         # manifest, tools, safety level
afe test telecom/network-ops-assistant         # run its 12 eval cases
```

```python
from agents_for_everything import AgentRunner

payload = {"alerts": [], "kpis": {"throughput_mbps": [100, 100, 100, 100, 100]}}  # from evals/cases.jsonl
result = AgentRunner().run("telecom/network-ops-assistant", payload)
print(result.output)
```

> No `afe` command yet? See [Install the CLI](../../../../README.md#-quick-start).

## 🧩 How it works

```mermaid
flowchart LR
    IN[/"Input"/] --> AG["Network Ops Assistant"]
    AG --> OUT[/"Output"/]
    AG -. uses .-> D0["devops/alert-triager"]
    AG -. uses .-> D1["data/anomaly-detector"]
```

1. The input is validated against [`input.schema.json`](schemas/input.schema.json).
2. The runtime enforces safety level **S1** and allows only the tools declared in [`tools.yaml`](tools.yaml).
3. The agent follows its [system prompt](prompts/system.md) using the `augmented-llm` pattern, calling the agents it composes.
4. The output is validated against [`output.schema.json`](schemas/output.schema.json) before it is returned.

## 📥 Input

| Field | Type | Required | Notes |
|---|---|:---:|---|
| `alerts` | array of `object` | ✅ | Network alerts requiring triage. |
| `kpis` | `object` | ✅ | KPI names mapped to chronological numeric measurements. |
| `context` | `object` |  | Optional network and measurement context. |

## 📤 Output

| Field | Type | Required | Notes |
|---|---|:---:|---|
| `result` | `string` | ✅ |  |
| `priority` | `string` | ✅ | one of `critical`, `high`, `medium`, `low`, `unknown` |
| `alert_triage` | `object` \| `null` | ✅ |  |
| `kpi_anomalies` | array of `object` | ✅ |  |
| `recommendations` | array of `string` | ✅ |  |
| `requires_human_review` | `boolean` | ✅ |  |

## 🔗 Composes with

- **Uses:** [`devops/alert-triager`](../../../builders/devops/alert-triager/README.md), [`data/anomaly-detector`](../../../builders/data/anomaly-detector/README.md)
- **Used by agents:** _none yet_

## 🧰 Tools (MCP servers)

_No tools: this agent works only on its input._

## 🛡️ Safety and limits

| | |
|---|---|
| **Safety level** | **S1** — Reads data: Read-only tool scopes; untrusted input screened for prompt injection |
| **Autonomy** | **L1** — human executes |
| **Side effects** | none |
| **Needs approval for** | nothing |
| **Handles personal data** | no · retention: `none` |
| **Run limits** | 10 steps · 60 s · $0.02 max |

Full policy: [SECURITY.md](../../../../SECURITY.md).

## 📏 Evaluation

- **12 test cases** in [`evals/cases.jsonl`](evals/cases.jsonl), judged with [`evals/rubric.md`](evals/rubric.md).
- **Targets:** pass_rate ≥ 0.9 ([`eval.yaml`](evals/eval.yaml)).
- **Run:** `afe test telecom/network-ops-assistant`

## 🧠 Model requirements

- **Needs:** `structured_output`
- **Context:** 8,000+ tokens
- **Tested with:** `frontier-small`, `open-weights-8b`
- **Exports:** `python`, `typescript`, `mcp-server`, `a2a-card`, `agent-skill`, `subagent`

## ⚠️ Limitations

Requires schema-conforming input matching `schemas/input.schema.json`.

## 📁 Files

| File | Purpose |
|---|---|
| [`agent.yaml`](agent.yaml) | Manifest: the single source of truth |
| [`prompts/system.md`](prompts/system.md) | Instructions the model follows |
| [`schemas/`](schemas/input.schema.json) | Input and output contracts |
| [`tools.yaml`](tools.yaml) | MCP servers and permissions |
| [`evals/`](evals/eval.yaml) | Test cases, rubric, targets |
| `impl/` | Python and TypeScript implementations |
| [`examples/basic.md`](examples/basic.md) | Worked example |
| [`CHANGELOG.md`](CHANGELOG.md) | Version history |

## 🤝 Help improve this agent

Add eval cases (especially non-English and edge cases), a live-model implementation, or a framework adapter. Start with the [contributing guide](../../../../CONTRIBUTING.md), or [open an issue](https://github.com/rupeshbharambe24/agents-for-everything/issues/new?title=%5Btelecom/network-ops-assistant%5D%20) about this agent.

<!-- afe:end-generated -->
