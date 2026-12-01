# Source and changes

Arm P+ of amendment 42 is a third party's public bundle with our changes applied. The third-party files are not redistributed here; this folder holds only our changes.

- Base bundle: the Kaggle notebook https://www.kaggle.com/code/bliverrigpdoge/lb-0-22-3-tweaks-40-tool-calls-no-training, retrieved 30 Nov 2026, bundle digest a6c6460094d8 (first 12 hex characters of the SHA-256 of its FILES dictionary, as checked in that notebook). That notebook credits https://www.kaggle.com/code/verracodeguacas/gemma-4-agent-budget-fit-single-agent (version 5). Its prompt and configuration are the work of their authors.
- Our changes, in changes.patch: five check-every-edit lines from amendment 37 added to the implementation step, the budget line "one compile check or one targeted test" changed to "the checks in step 2", and the agent name changed to public_bundle_plus_checks.
- To rebuild P+: take the FILES dictionary from the base notebook, write its files to a folder named public_bundle, and apply changes.patch.
