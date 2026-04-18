import click

from deps_event_relay.entrypoint import run_service_processes, send_test_events


@click.group()
def cli() -> None:
    pass


@click.command()
def serve() -> None:
    run_service_processes()


@click.command()
def send_events() -> None:
    send_test_events()


if __name__ == "__main__":
    cli.add_command(serve)
    cli.add_command(send_events)
    cli()
