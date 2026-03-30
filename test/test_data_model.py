import pandas as pd
import pytest
import os
from pathlib import Path

# Vamos a simular la ejecución del script de Data Model
# Cargaremos un parquet temporal y veremos que las tablas se crean correctamente

@pytest.fixture
def sample_parquet(tmp_path):
    """
    Crea un parquet de ejemplo para usar en los tests
    """
    df = pd.DataFrame({
        "period": ["2026-03-28T00:00:00", "2026-03-29T00:00:00"],
        "capacity": [1000, 1200],
        "outage": [200, 150],
        "percentOutage": [20.0, 12.5]
    })

    file = tmp_path / "nuclear_outages.parquet"
    df.to_parquet(file)
    return file

def test_data_model_transformation(sample_parquet, tmp_path):
    """
    Verifica que dim_respondent, dim_metric y fact_energy
    se generen correctamente desde un parquet de ejemplo.
    """

    # 1️Carga del parquet
    df = pd.read_parquet(sample_parquet)

    # 2️⃣ Estandarización de columnas
    df = df.rename(columns={"percentOutage": "percent_outage"})

    # 3️⃣ dim_respondent
    if "respondent" in df.columns:
        dim_respondent = df[["respondent"]].drop_duplicates()
        dim_respondent = dim_respondent.rename(columns={"respondent": "respondent_id"})
    else:
        dim_respondent = pd.DataFrame({
            "respondent_id": ["NUCLEAR_TOTAL"],
            "respondent_name": ["Total Nuclear US"]
        })

    # 4dim_metric
    dim_metric = pd.DataFrame({
        "metric_id": ["capacity", "outage", "percent_outage"],
        "metric_name": ["Capacity", "Outage", "Outage Percentage"],
        "units": ["MW", "MW", "%"]
    })

    # fact_energy
    fact_energy = df.melt(
        id_vars=["period"],
        value_vars=["capacity", "outage", "percent_outage"],
        var_name="metric_id",
        value_name="value"
    )

    if "respondent" in df.columns:
        fact_energy["respondent_id"] = df["respondent"]
    else:
        fact_energy["respondent_id"] = "NUCLEAR_TOTAL"

    fact_energy["id"] = range(1, len(fact_energy) + 1)
    fact_energy = fact_energy[["id", "period", "respondent_id", "metric_id", "value"]]

    # =========================
    # ASSERTS / COMPROBACIONES
    # =========================

    # dim_respondent
    assert not dim_respondent.empty
    assert "respondent_id" in dim_respondent.columns
    assert "respondent_name" in dim_respondent.columns
    assert dim_respondent["respondent_id"].iloc[0] == "NUCLEAR_TOTAL"

    # dim_metric
    assert not dim_metric.empty
    assert all(col in dim_metric.columns for col in ["metric_id", "metric_name", "units"])
    assert "percent_outage" in dim_metric["metric_id"].values

    # fact_energy
    assert not fact_energy.empty
    assert all(col in fact_energy.columns for col in ["id", "period", "respondent_id", "metric_id", "value"])
    # Verifica que percent_outage esté presente en fact_energy
    assert "percent_outage" in fact_energy["metric_id"].values
    # Verifica que el primer valor coincida con el de df original
    first_percent = df["percent_outage"].iloc[0]
    fact_val = fact_energy[fact_energy["metric_id"] == "percent_outage"]["value"].iloc[0]
    assert fact_val == first_percent