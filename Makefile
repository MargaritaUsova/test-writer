PYTHON ?= python3

.PHONY: build-skills validate sandbox codex gigacode claude

build-skills:
	@$(PYTHON) scripts/build_skills.py

validate:
	@$(PYTHON) scripts/validate_skills.py

sandbox:
	@./scripts/sandbox.sh $(filter codex gigacode claude,$(MAKECMDGOALS))

ifneq ($(filter $(MAKECMDGOALS),codex gigacode claude),)
codex gigacode claude:
	@:
endif
