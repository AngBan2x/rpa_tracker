"""Entrypoint del bot."""

from .orchestrator import Orchestrator


def main() -> None:
    """Punto de entrada principal."""
    orchestrator = Orchestrator()
    orchestrator.run()


if __name__ == "__main__":
    main()