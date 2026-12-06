# Cascading Namespace Prefixes for Option Environment Variables

## Objective
Extend click.Option to accept envvar_prefixes: Sequence[str] | None = None and check {prefix}{name} in order before unprefixed envvar.
