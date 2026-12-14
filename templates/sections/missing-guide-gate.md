## Choose how to proceed without a test guide

For each affected module, look for a non-blank `TESTS.md` in the module root, then in the repository root. If either applies, use it and continue. A {{component_noun}} without tests can still have an applicable guide.

If neither location provides rules, ask once for the affected modules: “{{question_ru}}” Use the client's native multiple-choice tool when available; otherwise offer the same numbered choices in chat. Present only this question, then pause the workflow until the user selects an option. If the tool returns while the answer is pending, yield to the user. Leave the workflow paused until an explicit choice arrives; wait before starting another skill, running the build, or asking about {{wait_topics}}.

1. **Сначала создать TESTS.md** — run [init-test-guide](../init-test-guide/SKILL.md) for the affected modules{{init_extra}}, let it finish (including any framework choice), then read the resulting guide and resume this workflow for the originally selected changes.
2. **{{skip_option_ru}}** — continue directly using the project's build configuration and nearby {{nearby_tests}}. Skip guide creation.
