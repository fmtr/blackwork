from blackwork import cli


class Cli(cli.Cli, cli_parse_args=True):
    """

    Encrypt and restore repository secrets.

    """


def main() -> None:
    """

    Parse arguments and run the selected blackwork command.

    """
    Cli.launch_cli()


if __name__ == "__main__":
    main()
