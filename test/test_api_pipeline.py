# test/test_api_pipeline.py
import pytest
import pandas as pd
from fastapi.testclient import TestClient
from pathlib import Path
import os

# Importamos tu API
from api import app, load_data, DATA_PATH

client = TestClient(app)

# =====================================================
# Test Unitario: load_data()
# =====================================================
def test_load_data(tmp_path):
    """
    Prueba que load_data() carga correctamente un parquet
    y renombra percentOutage → percent_outage como float
    """
    # Creamos un parquet temporal
    test_file = tmp_path / "nuclear_outages.parquet"
    df = pd.DataFrame({
        "period": ["2026-03-28T00:00:00"],
        "capacity": [1000],
        "outage": [200],
        "percentOutage": [19.36]
    })
    df.to_parquet(test_file)

    # Sobrescribimos DATA_PATH temporal
    global DATA_PATH
    old_path = DATA_PATH
    DATA_PATH = test_file

    loaded = load_data()
    # Checamos que la columna esté renombrada
    assert "percent_outage" in loaded.columns
    # Checamos tipo float
    assert isinstance(loaded["percent_outage"].iloc[0], float)
    # Checamos valor exacto
    assert loaded["percent_outage"].iloc[0] == 19.36

    # Restauramos DATA_PATH original
    DATA_PATH = old_path


# =====================================================
# Test Endpoint Root "/"
# =====================================================
def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Nuclear Outages API running"}


# =====================================================
# Test Endpoint /data
# =====================================================
def test_data_endpoint():
    response = client.get("/data?limit=5")
    assert response.status_code == 200
    json_data = response.json()
    assert "total" in json_data
    assert "count" in json_data
    assert "data" in json_data
    assert isinstance(json_data["data"], list)
    assert len(json_data["data"]) <= 5


# =====================================================
# Test Endpoint /refresh
# =====================================================
def test_refresh_endpoint(monkeypatch):
    # Patch para no ejecutar realmente main.py
    monkeypatch.setattr("subprocess.run", lambda *a, **k: None)
    response = client.get("/refresh")
    assert response.status_code == 200
    assert "Datos actualizados correctamente" in response.json()["message"]