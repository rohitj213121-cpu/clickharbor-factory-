# Technical Explanation & Architecture Design — ClickHarbor-Factory

## 1. Repository & Starting Commit Selection
- **Target Repository**: `pallets/click` (Python CLI framework)
- **Base Commit**: `cdab890e57a30a9f437b88ce9652f7bfce980c1f` (Release v8.1.8 — verified stable commit where all existing tests pass).

## 2. Task Variation Strategy (5 Substantively Distinct Tasks)
Rather than superficial rewording, our factory generates 5 orthogonal feature-development tasks across distinct subsystems of `pallets/click`:
1. `task_01_envvar_cascade_prefixes`: Cascading namespace prefixes (`envvar_prefixes`) in `Option.resolve_envvar_value`.
2. `task_02_group_command_aliases`: Secondary subcommand aliasing in `Group.add_command` and `Group.get_command`.
3. `task_03_option_deprecation_warning`: CLI-source-triggered stderr deprecation notices in `Option.handle_parse_result`.
4. `task_04_json_dict_param_type`: Native `click.JSON_OBJECT` parameter validation type in `click.types`.
5. `task_05_context_execution_timer`: High-resolution monotonic telemetry timer (`Context.elapsed_ms`).

## 3. Harbor 0.25.x Package Isolation & Anti-Leakage
- Every generated package strictly conforms to Harbor 0.25.x directory standards (`instruction.md`, `solution/patch.diff`, `solution/solve.sh`, `tests/fail_to_pass.json`, `tests/pass_to_pass.json`, `environment/Dockerfile`, `task.toml`).
- Only `instruction.md` is visible to evaluated coding agents; reference diffs and verification test suites remain strictly isolated.

## 4. Validation Matrix & Repeatability
- Validated via Harbor CLI (`harbor run -p <task_dir> -a nop ...` yielding `0.0` baseline reward and `harbor run -p <task_dir> -a oracle ...` yielding `1.0` reference reward).
