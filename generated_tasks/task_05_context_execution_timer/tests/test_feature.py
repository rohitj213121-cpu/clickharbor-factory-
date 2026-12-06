import click
from click.testing import CliRunner

def test_context_elapsed_ms():
    @click.command()
    @click.pass_context
    def cli(ctx):
        assert ctx.elapsed_ms() >= 0.0
        click.echo("TIMED_OK")

    res = CliRunner().invoke(cli)
    assert res.exit_code == 0 and "TIMED_OK" in res.output
