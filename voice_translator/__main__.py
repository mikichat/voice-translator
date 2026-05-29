"""메인 진입점"""
from .tui import TranslatorTUI


def main():
    app = TranslatorTUI()
    app.run()


if __name__ == "__main__":
    main()
