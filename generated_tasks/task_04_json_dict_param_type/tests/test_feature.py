import click
from click.testing import CliRunner

def test_json_object_param_type():
    @click.command()
    @click.option("--config", type=click.JSON_OBJECT)
    def cli(config):
        click.echo(f"KEY={config['env']}")

    ok = CliRunner().invoke(cli, ["--config", '{"env": "prod"}'])
    assert ok.exit_code == 0 and "KEY=prod" in ok.output
