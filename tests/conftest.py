"""
Configuración de pytest: agrega la raíz del proyecto al PYTHONPATH.

Esto permite hacer `from src.config_loader import ...` en los tests
sin tener que instalar el paquete o modificar sys.path manualmente.
"""

import sys
from pathlib import Path

# tests/ está dentro del proyecto; el padre es la raíz
_project_root = Path(__file__).resolve().parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))
