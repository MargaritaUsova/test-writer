PYTHON ?= python3

.PHONY: validate sandbox codex gigacode claude

validate:
	@$(PYTHON) scripts/validate_skills.py

sandbox:
	@./scripts/sandbox.sh $(filter codex gigacode claude,$(MAKECMDGOALS))

ifneq ($(filter $(MAKECMDGOALS),codex gigacode claude),)
codex gigacode claude:
	@:
endif
