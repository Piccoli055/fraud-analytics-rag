import pandas as pd
import pytest

from scripts.load_paysim import build_sample


def make_df() -> pd.DataFrame:
    """DataFrame pequeno de mentira: 100 transações, 5 fraudes."""
    return pd.DataFrame({
        "step": range(100),
        "is_fraud": [1 if i % 20 == 0 else 0 for i in range(100)],
    })


def test_amostra_tem_o_tamanho_pedido():
    assert len(build_sample(make_df(), size=30)) == 30


def test_amostra_mantem_todas_as_fraudes():
    sample = build_sample(make_df(), size=30)
    assert sample["is_fraud"].sum() == 5


def test_amostra_fica_em_ordem_de_tempo():
    sample = build_sample(make_df(), size=30)
    assert sample["step"].is_monotonic_increasing


def test_mesma_semente_gera_mesma_amostra():
    df = make_df()
    pd.testing.assert_frame_equal(build_sample(df, size=30), build_sample(df, size=30))


def test_tamanho_menor_que_fraudes_gera_erro():
    with pytest.raises(ValueError):
        build_sample(make_df(), size=3)
