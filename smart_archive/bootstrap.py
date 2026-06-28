from __future__ import annotations

from pathlib import Path

from .config import CSV_PATH, DB_PATH, MODEL_PATH
from .data_generator import generate_dataset, save_dataset
from .database import has_data, initialize_database
from .model import save_artifact, train_model


def build_project_assets() -> dict[str, Path]:
    dataframe = generate_dataset()
    csv_path = save_dataset(dataframe, CSV_PATH)
    db_path = initialize_database(DB_PATH, dataframe)
    artifact = train_model(dataframe)
    model_path = save_artifact(artifact, MODEL_PATH)
    return {"csv_path": csv_path, "db_path": db_path, "model_path": model_path}


def ensure_project_assets() -> dict[str, Path]:
    if not CSV_PATH.exists() or not has_data(DB_PATH) or not MODEL_PATH.exists():
        return build_project_assets()
    return {"csv_path": CSV_PATH, "db_path": DB_PATH, "model_path": MODEL_PATH}
