# @agents-for-everything/core

Zero-dependency TypeScript runtime for [Agents for Everything](https://github.com/rupeshbharambe24/agents-for-everything) (`afe/v1`) agents.

It loads an agent folder (`agent.yaml`, JSON Schemas, system prompt), validates input and output against the schemas, calls a model provider, and returns a typed result with a trace span. It also exports agents as A2A Agent Cards and Agent Skills.

## Install

```bash
npm install @agents-for-everything/core
```

Requires Node.js 20 or later. Ships ES modules and TypeScript types.

## Quick start

Agents live in the [Agents for Everything repository](https://github.com/rupeshbharambe24/agents-for-everything). Clone it (or copy one agent folder, keeping `spec/types/` next to it), then point the runner at the repo root:

```ts
import { AgentRunner } from "@agents-for-everything/core";

const runner = new AgentRunner("/path/to/agents-for-everything");

const result = await runner.run(
  "agents/information/text/classifier",
  { text: "My card was charged twice", labels: ["billing", "technical", "shipping"] },
  { providerName: "ollama", model: "llama3.2" }
);

console.log(result.output); // validated against the agent's output schema
```

## Providers

| `providerName` | Model | Configuration |
|---|---|---|
| `mock` | Offline: fills the output schema from the input (no network) | none |
| `openai` | Any OpenAI-compatible chat completions API | `OPENAI_API_KEY`, optional `OPENAI_BASE_URL`, `AFE_MODEL` |
| `ollama` | Local models through Ollama | optional `OLLAMA_HOST` (default `http://localhost:11434`), `AFE_MODEL` |
| `auto` (default) | `AFE_PROVIDER` if set, else `openai` when `OPENAI_API_KEY` is set, else `ollama` when `OLLAMA_HOST` is set, else `mock` | |

You can also pass your own `ModelProvider` as the fourth argument to `runner.run`.

## What's exported

| Export | Purpose |
|---|---|
| `AgentRunner`, `loadAgentManifest` | Load and run `afe/v1` agents |
| `MockProvider`, `OpenAICompatProvider`, `OllamaProvider`, `resolveProvider` | Model providers |
| `validateJsonSchema` | Validate data against a JSON Schema (supports `afe://types/...` references) |
| `redactPii`, `requireApproval` | Safety helpers |
| `exportA2ACard`, `exportAgentSkillMd` | Export an agent as an A2A Agent Card or an Agent Skill |
| `parseYaml` | Minimal YAML parser used for manifests |

## Status

`0.x`: the API may change between minor versions. The TypeScript runtime runs an agent's prompt and schemas. Agents' Python-specific logic (`impl/python/agent.py`) is not executed here. See the [roadmap and open issues](https://github.com/rupeshbharambe24/agents-for-everything/issues).

## License

Apache-2.0
