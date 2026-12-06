import click
from click.testing import CliRunner

def test_cascading_envvar_prefixes():
    @click.command()
    @click.option("--port", type=int, envvar="PORT", envvar_prefixes=["PROD_", "STAGE_"])
    def cli(port):
        click.echo(f"PORT={port}")

    runner = CliRunner()
    assert "PORT=8080" in runner.invoke(cli, env={"STAGE_PORT": "8080", "PORT": "80"}).output
    assert "PORT=9090" in runner.invoke(cli, env={"PROD_PORT": "9090", "STAGE_PORT": "8080"}).output
