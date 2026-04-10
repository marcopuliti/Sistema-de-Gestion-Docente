#!/usr/bin/env python
import os
import sys
from dotenv import load_dotenv

load_dotenv()


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sgd.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "No se pudo importar Django. Verificá que esté instalado y "
            "activá tu entorno virtual."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
