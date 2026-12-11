"""Configuração central do projeto, lida do arquivo .env.

Todo o resto do código importa daqui em vez de ler o .env por conta própria.
Assim, se um nome de variável mudar, só este arquivo precisa mudar.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# Raiz do projeto: este arquivo está em src/, então a raiz é a pasta acima.
ROOT = Path(__file__).resolve().parent.parent

load_dotenv(ROOT / ".env")


def _sqlite_path(database_url: str) -> Path:
    """Converte 'sqlite:///data/paysim.db' em um caminho absoluto dentro do projeto."""
    prefix = "sqlite:///"
    if not database_url.startswith(prefix):
        raise ValueError(f"Só SQLite é suportado por enquanto: {database_url}")
    return ROOT / database_url.removeprefix(prefix)


PAYSIM_CSV_PATH = ROOT / os.getenv("PAYSIM_CSV_PATH", "data/raw/paysim.csv")
DB_PATH = _sqlite_path(os.getenv("DATABASE_URL", "sqlite:///data/paysim.db"))
SAMPLE_SIZE = int(os.getenv("SAMPLE_SIZE", "200000"))
