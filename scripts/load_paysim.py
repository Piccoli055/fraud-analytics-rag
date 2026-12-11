"""Carrega uma amostra do PaySim no SQLite.

Estratégia de amostragem: TODAS as fraudes + transações normais aleatórias
até completar SAMPLE_SIZE. A taxa de fraude da amostra fica inflada (~4%)
em relação ao dataset original (0,13%), de propósito: assim há casos
suficientes para os relatórios e para as investigações do bot.

Uso (na raiz do projeto, com o venv ativo):
    python -m scripts.load_paysim
"""
import sqlite3

import pandas as pd

from src.config import DB_PATH, PAYSIM_CSV_PATH, SAMPLE_SIZE

RANDOM_SEED = 42  # semente fixa: rodar de novo gera exatamente a mesma amostra

# Nomes originais do CSV -> nomes no banco (snake_case, padronizados)
COLUMNS = {
    "step": "step",
    "type": "type",
    "amount": "amount",
    "nameOrig": "name_orig",
    "oldbalanceOrg": "old_balance_orig",
    "newbalanceOrig": "new_balance_orig",
    "nameDest": "name_dest",
    "oldbalanceDest": "old_balance_dest",
    "newbalanceDest": "new_balance_dest",
    "isFraud": "is_fraud",
    "isFlaggedFraud": "is_flagged_fraud",
}

SCHEMA = """
CREATE TABLE transactions (
    id               INTEGER PRIMARY KEY,
    step             INTEGER NOT NULL,  -- hora da simulação (1 a 743)
    type             TEXT    NOT NULL,  -- PAYMENT, TRANSFER, CASH_OUT, CASH_IN, DEBIT
    amount           REAL    NOT NULL,
    name_orig        TEXT    NOT NULL,  -- conta de origem
    old_balance_orig REAL    NOT NULL,
    new_balance_orig REAL    NOT NULL,
    name_dest        TEXT    NOT NULL,  -- conta de destino (C = cliente, M = comerciante)
    old_balance_dest REAL    NOT NULL,
    new_balance_dest REAL    NOT NULL,
    is_fraud         INTEGER NOT NULL,  -- 1 = fraude (rótulo do dataset)
    is_flagged_fraud INTEGER NOT NULL   -- 1 = marcada pela regra do simulador
);

CREATE INDEX idx_transactions_step      ON transactions (step);
CREATE INDEX idx_transactions_type      ON transactions (type);
CREATE INDEX idx_transactions_name_orig ON transactions (name_orig);
CREATE INDEX idx_transactions_name_dest ON transactions (name_dest);
CREATE INDEX idx_transactions_is_fraud  ON transactions (is_fraud);
"""


def read_csv() -> pd.DataFrame:
    """Lê o CSV original e renomeia as colunas para snake_case."""
    df = pd.read_csv(PAYSIM_CSV_PATH)
    return df.rename(columns=COLUMNS)


def build_sample(df: pd.DataFrame, size: int, seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Todas as fraudes + normais aleatórias até 'size' linhas, em ordem de tempo."""
    frauds = df[df["is_fraud"] == 1]
    normals = df[df["is_fraud"] == 0]

    n_normals = size - len(frauds)
    if n_normals < 0:
        raise ValueError(f"SAMPLE_SIZE ({size}) é menor que o número de fraudes ({len(frauds)})")

    sample = pd.concat([frauds, normals.sample(n=n_normals, random_state=seed)])
    # ordena pelo tempo e, no empate, pela posição original no CSV
    return sample.sort_index().reset_index(drop=True)


def save_to_sqlite(df: pd.DataFrame) -> None:
    """Recria o banco do zero e insere a amostra na tabela transactions."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    DB_PATH.unlink(missing_ok=True)  # apaga o banco antigo: o script pode rodar de novo

    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA)
        df.to_sql("transactions", conn, if_exists="append", index=False)


def main() -> None:
    print(f"Lendo {PAYSIM_CSV_PATH} ...")
    df = read_csv()
    print(f"  {len(df):,} linhas no CSV")

    sample = build_sample(df, SAMPLE_SIZE)
    n_frauds = int(sample["is_fraud"].sum())
    print(f"Amostra: {len(sample):,} linhas, {n_frauds:,} fraudes ({n_frauds / len(sample):.2%})")

    save_to_sqlite(sample)
    print(f"Banco salvo em {DB_PATH}")


if __name__ == "__main__":
    main()
