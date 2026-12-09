
from outwiker.build.buildfacts import BuildFacts


def display_version():
    """Display current version"""
    print(f'Current OutWiker version: {BuildFacts().version}')
