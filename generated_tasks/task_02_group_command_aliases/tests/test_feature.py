import click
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
