import click
from click.testing import CliRunner

def test_option_deprecation_warning():
    @click.command()
    @click.option("--legacy", default=False, is_flag=True, deprecated_msg="Use --modern instead.")
    def cli(legacy):
        click.echo("OK")

    res = CliRunner().invoke(cli, ["--legacy"])
    assert "DeprecationWarning: Use --modern instead." in res.output
