"""Punto de entrada principal para el Autómata de Reconocimiento de Números."""

from src.cli.menu import InteractiveMenu


def main() -> None:
    menu = InteractiveMenu()
    menu.run()


if __name__ == "__main__":
    main()
