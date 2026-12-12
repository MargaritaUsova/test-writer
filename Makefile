.PHONY: sandbox

sandbox:
	@./scripts/sandbox.sh $(filter gigacode,$(MAKECMDGOALS))

ifeq ($(MAKECMDGOALS),sandbox gigacode)
.PHONY: gigacode
gigacode:
	@:
endif
