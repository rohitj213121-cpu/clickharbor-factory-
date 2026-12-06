import json
from pathlib import Path

BASE_REPO = "https://github.com"
BASE_COMMIT = "cdab890e57a30a9f437b88ce9652f7bfce980c1f"

TASKS = [
    ("task_01_envvar_cascade_prefixes", "Cascading Namespace Prefixes for Option Environment Variables",
     "Extend click.Option to accept envvar_prefixes: Sequence[str] | None = None and check {prefix}{name} in order before unprefixed envvar.",
     """diff --git a/src/click/core.py b/src/click/core.py
--- a/src/click/core.py
+++ b/src/click/core.py
@@ -2450,6 +2450,7 @@ class Option(Parameter):
         show_envvar: bool = False,
         envvar: str | Sequence[str] | None = None,
+        envvar_prefixes: Sequence[str] | None = None,
         **attrs: t.Any,
     ) -> None:
         super().__init__(param_decls, type=type, multiple=multiple, **attrs)
@@ -2465,6 +2466,7 @@ class Option(Parameter):
         self.show_envvar = show_envvar
         self.envvar = envvar
+        self.envvar_prefixes = envvar_prefixes
 
     def resolve_envvar_value(self, ctx: Context) -> str | None:
         rv = super().resolve_envvar_value(ctx)
@@ -2472,6 +2474,12 @@ class Option(Parameter):
             return rv
         if self.envvar is not None:
             rvs = [self.envvar] if isinstance(self.envvar, str) else list(self.envvar)
+            if self.envvar_prefixes:
+                for prefix in self.envvar_prefixes:
+                    for env in rvs:
+                        val = os.environ.get(f"{prefix}{env}")
+                        if val is not None:
+                            return val
             for env in rvs:
                 rv = os.environ.get(env)
                 if rv is not None:
""",
     """import click
from click.testing import CliRunner

def test_cascading_envvar_prefixes():
    @click.command()
    @click.option("--port", type=int, envvar="PORT", envvar_prefixes=["PROD_", "STAGE_"])
    def cli(port):
        click.echo(f"PORT={port}")

    runner = CliRunner()
    assert "PORT=8080" in runner.invoke(cli, env={"STAGE_PORT": "8080", "PORT": "80"}).output
    assert "PORT=9090" in runner.invoke(cli, env={"PROD_PORT": "9090", "STAGE_PORT": "8080"}).output
"""),
    ("task_02_group_command_aliases", "Native Subcommand Aliasing in click.Group",
     "Allow click.Group.add_command to register aliases so subcommands can be invoked via shorthand names while keeping list_commands canonical.",
     """diff --git a/src/click/core.py b/src/click/core.py
--- a/src/click/core.py
+++ b/src/click/core.py
@@ -1610,12 +1610,20 @@ class Group(MultiCommand):
     def __init__(self, name: str | None = None, commands: MutableMapping[str, Command] | None = None, **attrs: t.Any) -> None:
         super().__init__(name, **attrs)
         self.commands: MutableMapping[str, Command] = commands or {}
+        self._aliases: dict[str, str] = {}
 
-    def add_command(self, cmd: Command, name: str | None = None) -> None:
+    def add_command(self, cmd: Command, name: str | None = None, aliases: Sequence[str] | None = None) -> None:
         name = name or cmd.name
         if name is None:
             raise TypeError("Command has no name.")
         self.commands[name] = cmd
+        if aliases:
+            for alias in aliases:
+                self._aliases[alias] = name
+
+    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:
+        target = self._aliases.get(cmd_name, cmd_name)
+        return self.commands.get(target)
""",
     """import click
from click.testing import CliRunner

def test_group_subcommand_aliases():
    @click.group()
    def cli():
        pass

    @click.command()
    def deploy():
        click.echo("DEPLOYED")

    cli.add_command(deploy, aliases=["d", "dep"])
    assert "DEPLOYED" in CliRunner().invoke(cli, ["d"]).output
"""),
    ("task_03_option_deprecation_warning", "Structured Deprecation Notices on Option Invocation",
     "Add deprecated_msg: str | None = None to click.Option that emits DeprecationWarning to stderr when explicitly passed on CLI.",
     """diff --git a/src/click/core.py b/src/click/core.py
--- a/src/click/core.py
+++ b/src/click/core.py
@@ -2452,6 +2452,7 @@ class Option(Parameter):
         envvar: str | Sequence[str] | None = None,
+        deprecated_msg: str | None = None,
         **attrs: t.Any,
     ) -> None:
         super().__init__(param_decls, type=type, multiple=multiple, **attrs)
@@ -2466,6 +2467,7 @@ class Option(Parameter):
         self.show_envvar = show_envvar
         self.envvar = envvar
+        self.deprecated_msg = deprecated_msg
 
     def handle_parse_result(self, ctx: Context, opts: Mapping[str, t.Any], args: list[str]) -> tuple[t.Any, list[str]]:
         value, remaining = super().handle_parse_result(ctx, opts, args)
+        if self.deprecated_msg and self.name and ctx.get_parameter_source(self.name) == ParameterSource.COMMANDLINE:
+            echo(f"DeprecationWarning: {self.deprecated_msg}", err=True)
         return value, remaining
""",
     """import click
from click.testing import CliRunner

def test_option_deprecation_warning():
    @click.command()
    @click.option("--legacy", default=False, is_flag=True, deprecated_msg="Use --modern instead.")
    def cli(legacy):
        click.echo("OK")

    res = CliRunner().invoke(cli, ["--legacy"])
    assert "DeprecationWarning: Use --modern instead." in res.output
"""),
    ("task_04_json_dict_param_type", "Built-in JSONObjectParamType for Structured CLI Payloads",
     "Introduce click.JSON_OBJECT in click.types to parse JSON object strings into Python dict instances.",
     """diff --git a/src/click/types.py b/src/click/types.py
--- a/src/click/types.py
+++ b/src/click/types.py
@@ -1050,3 +1050,20 @@ class Tuple(CompositeParamType):
+class JSONObjectParamType(ParamType):
+    name = "json_object"
+
+    def convert(self, value: t.Any, param: Parameter | None, ctx: Context | None) -> dict[str, t.Any]:
+        if isinstance(value, dict):
+            return value
+        import json
+        try:
+            parsed = json.loads(value)
+        except Exception as exc:
+            self.fail(f"Invalid JSON payload: {exc}", param, ctx)
+        if not isinstance(parsed, dict):
+            self.fail("JSON payload must decode to an object/dictionary.", param, ctx)
+        return parsed
+
+JSON_OBJECT = JSONObjectParamType()
""",
     """import click
from click.testing import CliRunner

def test_json_object_param_type():
    @click.command()
    @click.option("--config", type=click.JSON_OBJECT)
    def cli(config):
        click.echo(f"KEY={config['env']}")

    ok = CliRunner().invoke(cli, ["--config", '{"env": "prod"}'])
    assert ok.exit_code == 0 and "KEY=prod" in ok.output
"""),
    ("task_05_context_execution_timer", "Context-Scoped Execution Telemetry Metadata",
     "Record monotonic start timestamps on Context.__enter__ and expose Context.elapsed_ms() -> float.",
     """diff --git a/src/click/core.py b/src/click/core.py
--- a/src/click/core.py
+++ b/src/click/core.py
@@ -680,6 +680,7 @@ class Context:
         self._exit_stack = ExitStack()
+        self._started_at: float | None = None
 
     def __enter__(self) -> Context:
         self._depth += 1
+        if self._started_at is None:
+            self._started_at = time.perf_counter()
         push_context(self)
         return self
+
+    def elapsed_ms(self) -> float:
+        if self._started_at is None:
+            return 0.0
+        return (time.perf_counter() - self._started_at) * 1000.0
""",
     """import click
from click.testing import CliRunner

def test_context_elapsed_ms():
    @click.command()
    @click.pass_context
    def cli(ctx):
        assert ctx.elapsed_ms() >= 0.0
        click.echo("TIMED_OK")

    res = CliRunner().invoke(cli)
    assert res.exit_code == 0 and "TIMED_OK" in res.output
""")
]

DOCKERFILE = f"""FROM python:3.11-slim
RUN apt-get update && apt-get install -y git patch && rm -rf /var/lib/apt/lists/*
WORKDIR /app
RUN git clone {BASE_REPO} /app && git checkout {BASE_COMMIT} && pip install --no-cache-dir -e . pytest
"""

def build():
    root = Path("generated_tasks")
    for tid, title, desc, patch, test_code in TASKS:
        tdir = root / tid
        for sub in ("solution", "tests", "environment"):
            (tdir / sub).mkdir(parents=True, exist_ok=True)
        (tdir / "instruction.md").write_text(f"# {title}\n\n## Objective\n{desc}\n")
        (tdir / "task.toml").write_text(
            f'version = "1.0"\n\n[metadata]\ntask_id = "{tid}"\ntitle = "{title}"\n'
            f'repo = "pallets/click"\nbase_commit = "{BASE_COMMIT}"\nlicense = "BSD-3-Clause"\n\n'
            f'[verifier]\ntimeout_sec = 180.0\n\n[agent]\ntimeout_sec = 600.0\n'
        )
        (tdir / "environment/Dockerfile").write_text(DOCKERFILE)
        (tdir / "solution/patch.diff").write_text(patch.strip() + "\n")
        (tdir / "solution/solve.sh").write_text("#!/bin/bash\nset -e\ncd /app\ngit apply /solution/patch.diff\n")
        (tdir / "solution/solve.sh").chmod(0o755)
        (tdir / "tests/test_feature.py").write_text(test_code.strip() + "\n")
        (tdir / "tests/fail_to_pass.json").write_text(json.dumps(["tests/test_feature.py"], indent=2) + "\n")
        (tdir / "tests/pass_to_pass.json").write_text(json.dumps(["tests/test_basic.py", "tests/test_options.py"], indent=2) + "\n")
        (tdir / "tests/test.sh").write_text(
            '#!/bin/bash\nset -e\nmkdir -p /logs/verifier\ncp /tests/test_feature.py /app/tests/test_feature.py\n'
            'if pytest /app/tests/test_feature.py /app/tests/test_basic.py -q; then\n  echo "1.0" > /logs/verifier/reward.txt\nelse\n  echo "0.0" > /logs/verifier/reward.txt\n  exit 1\nfi\n'
        )
        (tdir / "tests/test.sh").chmod(0o755)
        print(f"[OK] Generated {tid}")

if __name__ == "__main__":
    build()
