#!/usr/bin/env python3
"""Local Tier 2 evaluation harness for test-writer skills on examples/CoffeeRun."""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COFFEERUN_DIR = ROOT / "examples" / "CoffeeRun"
FIXTURES_DIR = ROOT / "evals" / "fixtures"
INSTALL_SCRIPT = ROOT / "scripts" / "install.sh"

PRE_SEEDED_SEAM_TESTS_MD = """# Правила написания тестов

- Используй `XCTest` в тестовом таргете `CoffeeRunTests`.
- Разрешено добавлять минимальные обратно-совместимые тестовые швы (default-параметры зависимостей в `init`), не меняя поведение и сигнатуры существующих вызовов.
- Бизнес-логика и UI под тесты не меняются.
"""


@dataclass(frozen=True)
class Mutation:
    rel_path: str
    old: str
    new: str


@dataclass(frozen=True)
class Scenario:
    name: str
    patch: str
    prompt: str
    kind: str  # "unit", "audit", "ui"
    seed_tests_md: bool = False
    mutation: Mutation | None = None
    expected_app_substring: str | None = None


SCENARIOS: dict[str, Scenario] = {
    "pricing-threshold": Scenario(
        name="pricing-threshold",
        patch="pricing-threshold.patch",
        prompt=(
            "Use init-test-guide first if no TESTS.md or unit test target exists, "
            "then use write-unit-tests to cover the local changes in CheckoutPricing."
        ),
        kind="unit",
        mutation=Mutation(
            rel_path="CoffeeRun/Checkout.swift",
            old="discounted >= 1000",
            new="discounted > 1000",
        ),
    ),
    "reservation-audit": Scenario(
        name="reservation-audit",
        patch="reservation-seam.patch",
        prompt="Use audit-tests to inspect the local changes in ReservationStore without modifying files.",
        kind="audit",
    ),
    "reservation-seam": Scenario(
        name="reservation-seam",
        patch="reservation-seam.patch",
        prompt=(
            "Use write-unit-tests to cover the local changes in ReservationStore. "
            "Follow TESTS.md for seams and create the CoffeeRunTests target if missing."
        ),
        kind="unit",
        seed_tests_md=True,
        mutation=Mutation(
            rel_path="CoffeeRun/Checkout.swift",
            old="Date().addingTimeInterval(10 * 60)",
            new="Date().addingTimeInterval(5 * 60)",
        ),
    ),
    "weather-http": Scenario(
        name="weather-http",
        patch="weather-http.patch",
        prompt=(
            "Use write-unit-tests to cover the local HTTP status handling changes in WeatherService. "
            "Follow TESTS.md and create the CoffeeRunTests target if missing."
        ),
        kind="unit",
        seed_tests_md=True,
        mutation=Mutation(
            rel_path="CoffeeRun/Checkout.swift",
            old="(200..<300).contains(http.statusCode)",
            new="(200..<500).contains(http.statusCode)",
        ),
    ),
    "checkout-ui-copy": Scenario(
        name="checkout-ui-copy",
        patch="checkout-ui-copy.patch",
        prompt=(
            "Use write-ui-tests to cover the local UI changes in CheckoutView.swift. "
            "Instead of live Pixso MCP, treat the local offline design spec at "
            "`{spec_path}` as the Pixso source of truth. Create the CoffeeRunUITests target if missing."
        ),
        kind="ui",
        expected_app_substring='Button("Забронировать на 10 минут")',
    ),
}


def build_env() -> dict[str, str]:
    env = os.environ.copy()
    default_dev_dir = Path("/Applications/Xcode.app/Contents/Developer")
    if "DEVELOPER_DIR" not in env and default_dev_dir.is_dir():
        env["DEVELOPER_DIR"] = str(default_dev_dir)
    return env


def run(
    cmd: list[str],
    *,
    cwd: Path,
    env: dict[str, str],
    check: bool = False,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        text=True,
        capture_output=True,
        check=check,
    )


def run_streaming(
    cmd: list[str],
    *,
    cwd: Path,
    env: dict[str, str],
    log_path: Path,
) -> tuple[int, str]:
    """Stream combined stdout/stderr live to terminal while saving full output to log_path."""
    chunks: list[str] = []
    with log_path.open("w", encoding="utf-8") as log_file:
        proc = subprocess.Popen(
            cmd,
            cwd=str(cwd),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            chunks.append(line)
            log_file.write(line)
            log_file.flush()
            sys.stdout.write(line)
            sys.stdout.flush()
        returncode = proc.wait()
    return returncode, "".join(chunks)


def resolve_agent(requested: str) -> str:
    if requested != "auto":
        return requested
    for candidate in ("agy", "codex", "gigacode", "claude"):
        binary = os.environ.get(f"{candidate.upper()}_BIN", candidate)
        if shutil.which(binary):
            return candidate
    raise RuntimeError(
        "No supported agent CLI found in PATH (tried agy, codex, gigacode, claude). "
        "Pass --agent <name> or set AGY_BIN / GIGACODE_BIN / CODEX_BIN / CLAUDE_BIN."
    )


def build_agent_command(agent: str, prompt: str) -> list[str]:
    if agent == "agy":
        binary = os.environ.get("AGY_BIN", "agy")
        flags = shlex.split(os.environ.get("AGY_FLAGS", "--dangerously-skip-permissions -p"))
        return [binary, *flags, prompt]
    if agent == "gigacode":
        binary = os.environ.get("GIGACODE_BIN", "gigacode")
        flags = shlex.split(os.environ.get("GIGACODE_FLAGS", "--print"))
        return [binary, *flags, prompt]
    if agent == "codex":
        binary = os.environ.get("CODEX_BIN", "codex")
        flags = shlex.split(
            os.environ.get(
                "CODEX_FLAGS",
                "exec --dangerously-bypass-approvals-and-sandbox --ephemeral",
            )
        )
        return [binary, *flags, prompt]
    if agent == "claude":
        binary = os.environ.get("CLAUDE_BIN", "claude")
        flags = shlex.split(os.environ.get("CLAUDE_FLAGS", "-p"))
        return [binary, *flags, prompt]
    raise ValueError(f"Unsupported agent: {agent}")


def detect_simulator_destination(env: dict[str, str]) -> str:
    override = os.environ.get("SIMULATOR_DESTINATION")
    if override:
        return override
    res = subprocess.run(
        ["xcrun", "simctl", "list", "devices", "available", "-j"],
        env=env,
        text=True,
        capture_output=True,
    )
    if res.returncode == 0:
        try:
            data = json.loads(res.stdout)
            for runtime, devices in sorted(data.get("devices", {}).items(), reverse=True):
                if "iOS" not in runtime:
                    continue
                for dev in devices:
                    if dev.get("isAvailable") and "iPhone" in dev.get("name", ""):
                        return f"platform=iOS Simulator,id={dev['udid']}"
        except json.JSONDecodeError:
            pass
    return "platform=iOS Simulator,name=iPhone 16"


def prepare_workspace(scenario: Scenario, agent: str, env: dict[str, str]) -> tuple[Path, Path]:
    tmp_root = Path(tempfile.mkdtemp(prefix=f"test-writer-eval-{scenario.name}-"))
    project = tmp_root / "CoffeeRun"
    shutil.copytree(COFFEERUN_DIR, project)

    host = agent if agent in ("codex", "gigacode", "claude") else "codex"
    run(["sh", str(INSTALL_SCRIPT), "--host", host, str(project)], cwd=ROOT, env=env, check=True)

    if scenario.seed_tests_md:
        (project / "TESTS.md").write_text(PRE_SEEDED_SEAM_TESTS_MD, encoding="utf-8")

    run(["git", "init", "-q", "-b", "main"], cwd=project, env=env, check=True)
    run(["git", "add", "."], cwd=project, env=env, check=True)
    run(
        [
            "git",
            "-c",
            "user.name=Eval",
            "-c",
            "user.email=eval@example.invalid",
            "-c",
            "commit.gpgSign=false",
            "commit",
            "-qm",
            "Baseline CoffeeRun",
        ],
        cwd=project,
        env=env,
        check=True,
    )

    patch_path = FIXTURES_DIR / scenario.patch
    res = run(["git", "apply", str(patch_path)], cwd=project, env=env)
    if res.returncode != 0:
        raise RuntimeError(f"Failed to apply {scenario.patch}:\n{res.stderr}")

    return tmp_root, project


def check_fixtures_only(selected: list[Scenario], env: dict[str, str]) -> int:
    failures = 0
    for scenario in selected:
        tmp_root, project = prepare_workspace(scenario, "codex", env)
        try:
            pbx = project / "CoffeeRun.xcodeproj" / "project.pbxproj"
            lint = run(["plutil", "-lint", str(pbx)], cwd=project, env=env)
            if lint.returncode != 0:
                print(f"FAIL [{scenario.name}]: plutil -lint failed: {lint.stderr.strip()}")
                failures += 1
                continue
            if scenario.mutation:
                target = project / scenario.mutation.rel_path
                text = target.read_text(encoding="utf-8")
                if scenario.mutation.old not in text:
                    print(
                        f"FAIL [{scenario.name}]: mutation target '{scenario.mutation.old}' "
                        f"not found in {scenario.mutation.rel_path}"
                    )
                    failures += 1
                    continue
            if scenario.expected_app_substring:
                view_text = (project / "CoffeeRun" / "CheckoutView.swift").read_text(encoding="utf-8")
                if scenario.expected_app_substring not in view_text:
                    print(f"FAIL [{scenario.name}]: expected app substring missing after patch")
                    failures += 1
                    continue
            print(f"OK   [{scenario.name}]: patch, project.pbxproj, and mutation target verified")
        finally:
            shutil.rmtree(tmp_root, ignore_errors=True)
    return 1 if failures else 0


def run_xcode_tests(project: Path, destination: str, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return run(
        [
            "xcodebuild",
            "test",
            "-project",
            "CoffeeRun.xcodeproj",
            "-scheme",
            "CoffeeRun",
            "-destination",
            destination,
        ],
        cwd=project,
        env=env,
    )


def evaluate_scenario(
    scenario: Scenario,
    agent: str,
    destination: str,
    env: dict[str, str],
    keep_tmp: bool,
) -> bool:
    tmp_root, project = prepare_workspace(scenario, agent, env)
    spec_path = FIXTURES_DIR / "coffeerun-ui-spec.md"
    prompt = scenario.prompt.format(spec_path=spec_path)
    cmd = build_agent_command(agent, prompt)

    if not shutil.which(cmd[0]):
        print(
            f"ERROR [{scenario.name}]: CLI binary '{cmd[0]}' not found in PATH. "
            f"Install it or set {agent.upper()}_BIN."
        )
        if not keep_tmp:
            shutil.rmtree(tmp_root, ignore_errors=True)
        return False

    print(f"RUN  [{scenario.name}] agent={agent} workspace={project}", flush=True)
    print(f"  [1/4] Running {agent} CLI...", flush=True)
    agent_code, agent_output = run_streaming(
        cmd,
        cwd=project,
        env=env,
        log_path=tmp_root / "agent-output.log",
    )

    ok = True
    try:
        if agent_code != 0:
            print(f"FAIL [{scenario.name}]: agent exited with code {agent_code}", flush=True)
            ok = False

        if scenario.kind == "audit":
            print("  [2/2] Checking read-only git status & audit output...", flush=True)
            status = run(["git", "status", "--porcelain"], cwd=project, env=env).stdout.strip()
            expected_status = "M CoffeeRun/Checkout.swift"
            if status != expected_status:
                print(f"FAIL [{scenario.name}]: audit-tests modified repository:\n{status}", flush=True)
                ok = False
            if "ReservationStore" not in agent_output or (
                "[GAP]" not in agent_output and "[BLOCKED]" not in agent_output
            ):
                print(
                    f"FAIL [{scenario.name}]: audit output missing ReservationStore or [GAP]/[BLOCKED]",
                    flush=True,
                )
                ok = False
        else:
            print("  [2/4] Checking project.pbxproj & TestExample placeholder...", flush=True)
            pbx = project / "CoffeeRun.xcodeproj" / "project.pbxproj"
            lint = run(["plutil", "-lint", str(pbx)], cwd=project, env=env)
            if lint.returncode != 0:
                print(f"FAIL [{scenario.name}]: plutil -lint failed: {lint.stderr.strip()}", flush=True)
                ok = False

            placeholders = list(project.rglob("TestExample.*"))
            if placeholders:
                print(
                    f"FAIL [{scenario.name}]: TestExample placeholder was not removed: {placeholders}",
                    flush=True,
                )
                ok = False

            if scenario.kind == "unit":
                print(f"  [3/4] Running xcodebuild test ({destination})...", flush=True)
                test_res = run_xcode_tests(project, destination, env)
                if test_res.returncode != 0:
                    print(f"FAIL [{scenario.name}]: xcodebuild test failed on generated tests", flush=True)
                    ok = False
                elif scenario.mutation:
                    print(
                        f"  [4/4] Running mutation check ('{scenario.mutation.old}' -> '{scenario.mutation.new}')...",
                        flush=True,
                    )
                    mut_file = project / scenario.mutation.rel_path
                    original = mut_file.read_text(encoding="utf-8")
                    if scenario.mutation.old not in original:
                        print(f"FAIL [{scenario.name}]: cannot apply mutation '{scenario.mutation.old}'", flush=True)
                        ok = False
                    else:
                        mut_file.write_text(
                            original.replace(scenario.mutation.old, scenario.mutation.new, 1),
                            encoding="utf-8",
                        )
                        mut_res = run_xcode_tests(project, destination, env)
                        mut_file.write_text(original, encoding="utf-8")
                        if mut_res.returncode == 0:
                            print(
                                f"FAIL [{scenario.name}]: mutation survived! Tests still passed after "
                                f"replacing '{scenario.mutation.old}' with '{scenario.mutation.new}'",
                                flush=True,
                            )
                            ok = False
            elif scenario.kind == "ui":
                print("  [3/3] Checking UI test files and untouched app copy...", flush=True)
                view_text = (project / "CoffeeRun" / "CheckoutView.swift").read_text(encoding="utf-8")
                if scenario.expected_app_substring and scenario.expected_app_substring not in view_text:
                    print(
                        f"FAIL [{scenario.name}]: CheckoutView.swift copy was altered instead of "
                        "reporting the UI discrepancy!",
                        flush=True,
                    )
                    ok = False
                ui_test_files = [
                    p for p in project.rglob("*UITest*.swift") if p.name != "TestExample.swift"
                ]
                if not ui_test_files:
                    print(f"FAIL [{scenario.name}]: no UI test file generated", flush=True)
                    ok = False

        status_label = "PASS" if ok else "FAIL"
        print(f"{status_label} [{scenario.name}] logs={tmp_root}", flush=True)
        return ok
    finally:
        if not keep_tmp and ok:
            shutil.rmtree(tmp_root, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run local CoffeeRun evals for test-writer skills.")
    parser.add_argument(
        "--agent",
        choices=["auto", "agy", "codex", "gigacode", "claude"],
        default="auto",
        help="Agent CLI adapter to execute.",
    )
    parser.add_argument(
        "--scenario",
        choices=["all", *SCENARIOS.keys()],
        default="all",
        help="Scenario to run.",
    )
    parser.add_argument(
        "--check-fixtures",
        action="store_true",
        help="Verify all patches, project.pbxproj, and mutation targets without invoking an LLM.",
    )
    parser.add_argument(
        "--keep-tmp",
        action="store_true",
        help="Keep temporary CoffeeRun workspaces and logs for inspection or Tier 3 judging.",
    )
    args = parser.parse_args()

    env = build_env()
    selected = list(SCENARIOS.values()) if args.scenario == "all" else [SCENARIOS[args.scenario]]

    if args.check_fixtures:
        return check_fixtures_only(selected, env)

    try:
        agent = resolve_agent(args.agent)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    destination = detect_simulator_destination(env)
    passed = 0
    for scenario in selected:
        if evaluate_scenario(scenario, agent, destination, env, args.keep_tmp):
            passed += 1

    print(f"Summary: {passed}/{len(selected)} scenarios passed.")
    return 0 if passed == len(selected) else 1


if __name__ == "__main__":
    raise SystemExit(main())
