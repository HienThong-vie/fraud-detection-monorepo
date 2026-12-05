# Development guide

FraudLM uses a custom GPT-2 architecture, pretrained weights and LoRA instruction fine-tuning. It supports analyst review, not independent fraud classification or customer decisions.

- Follow `DEVICE_GUIDE.md` for the device profiles, interpreter, hardware and run commands. The CPU profile uses the CPU; the Colab and RTX 5060 profiles use CUDA.
- The build plan (`PLAN.md`) records the original architecture decisions, module interfaces and validation gates, and the team log (`TEAM_LOG.md`) preserves technical run notes; both are now sections of [`docs/ARCHITECTURE_AND_LOGS.md`](../../docs/ARCHITECTURE_AND_LOGS.md) at the repository root, and historical hardware and model references may differ from the current device profile.
- Test model changes on `gpt2-small` and small inputs first. Keep long runs resumable and record seeds, configuration, data hashes and checkpoint hashes.
- Preserve source attribution, licences and each training example's provenance. The `source` field is data lineage, not a code-author label.
- Keep adapters, private datasets, pretrained caches and credentials out of Git. Follow [`docs/DISTRIBUTION.md`](../../docs/DISTRIBUTION.md) before sharing them.
- Separate raw generations from deterministic calculations and guard replacements in evaluation. Previously reviewed examples are regression checks, not a new blind test.
- Never use protected attributes as reasons for a fraud decision. Keep score/threshold facts grounded in the supplied classifier context.
