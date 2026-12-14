PYTHON ?= python3
AGENT ?= auto
SCENARIO ?= all

.PHONY: validate sandbox eval eval-check codex gigacode claude

validate:
	@$(PYTHON) scripts/validate_skills.py

eval-check:
	@$(PYTHON) evals/run_evals.py --check-fixtures --scenario $(SCENARIO)

eval:
	@$(PYTHON) evals/run_evals.py --agent $(AGENT) --scenario $(SCENARIO)

sandbox:
	@./scripts/sandbox.sh $(filter codex gigacode claude,$(MAKECMDGOALS))

ifneq ($(filter $(MAKECMDGOALS),codex gigacode claude),)
codex gigacode claude:
	@:
endif
