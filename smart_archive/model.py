from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import joblib
import pandas as pd
from sklearn.feature_extraction import DictVectorizer
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

from .config import RANDOM_SEED
from .utils import normalize_text, tokenize


@dataclass
class ModelArtifact:
    model: DecisionTreeClassifier
    vectorizer: DictVectorizer
    accuracy: float
    sample_predictions: list[dict[str, object]]
    top_features: list[dict[str, object]]
    class_report: dict[str, object]


def _record_features(record: dict[str, object]) -> dict[str, object]:
    text = f"{record['nama_file']} {record['keyword']}"
    tokens = tokenize(text)
    features: dict[str, object] = {
        "jenis": record["jenis"],
        "tahun": int(record["tahun"]),
    }
    for token in tokens:
        features[token] = 1
    return features


def build_feature_rows(dataframe: pd.DataFrame) -> list[dict[str, object]]:
    return [_record_features(row) for row in dataframe.to_dict(orient="records")]


def train_model(dataframe: pd.DataFrame) -> ModelArtifact:
    if dataframe.empty:
        raise ValueError("Dataset kosong, model tidak dapat dilatih.")

    feature_rows = build_feature_rows(dataframe)
    target = dataframe["kategori"].tolist()

    vectorizer = DictVectorizer(sparse=False)
    full_matrix = vectorizer.fit_transform(feature_rows)

    class_counts = dataframe["kategori"].value_counts()
    can_split = len(dataframe) >= 4 and len(class_counts) > 1 and int(class_counts.min()) >= 2

    if can_split:
        x_train, x_test, y_train, y_test = train_test_split(
            feature_rows,
            target,
            test_size=0.25,
            random_state=RANDOM_SEED,
            stratify=target,
        )

        x_train_matrix = vectorizer.transform(x_train)
        x_test_matrix = vectorizer.transform(x_test)

        model = DecisionTreeClassifier(
            random_state=RANDOM_SEED,
            max_depth=None,
            min_samples_leaf=1,
        )
        model.fit(x_train_matrix, y_train)
        predictions = model.predict(x_test_matrix)
        accuracy = float(accuracy_score(y_test, predictions))
        report = classification_report(y_test, predictions, output_dict=True, zero_division=0)
    else:
        x_test_matrix = full_matrix
        y_test = target
        model = DecisionTreeClassifier(
            random_state=RANDOM_SEED,
            max_depth=None,
            min_samples_leaf=1,
        )
        model.fit(full_matrix, target)
        predictions = model.predict(x_test_matrix)
        accuracy = float(accuracy_score(y_test, predictions))
        report = {
            "note": "Dataset terlalu kecil atau kelas belum cukup seimbang untuk train-test split. Akurasi dihitung dari data latih penuh.",
            "accuracy": accuracy,
        }

    full_model = DecisionTreeClassifier(
        random_state=RANDOM_SEED,
        max_depth=None,
        min_samples_leaf=1,
    )
    full_model.fit(full_matrix, target)

    sample_predictions = []
    sample_rows = dataframe.sample(min(6, len(dataframe)), random_state=RANDOM_SEED)
    sample_matrix = vectorizer.transform(build_feature_rows(sample_rows))
    sample_outputs = full_model.predict(sample_matrix)
    for row, prediction in zip(sample_rows.to_dict(orient="records"), sample_outputs, strict=False):
        sample_predictions.append(
            {
                "nama_file": str(row["nama_file"]),
                "actual": str(row["kategori"]),
                "predicted": str(prediction),
                "jenis": str(row["jenis"]),
                "tahun": int(row["tahun"]),
            }
        )

    feature_importances = full_model.feature_importances_
    feature_names = vectorizer.get_feature_names_out()
    top_indices = feature_importances.argsort()[::-1][:10]
    top_features = [
        {"feature": feature_names[index], "importance": float(feature_importances[index])}
        for index in top_indices
        if feature_importances[index] > 0
    ]

    return ModelArtifact(
        model=full_model,
        vectorizer=vectorizer,
        accuracy=accuracy,
        sample_predictions=sample_predictions,
        top_features=top_features,
        class_report=report,
    )


def save_artifact(artifact: ModelArtifact, model_path: Path) -> Path:
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": artifact.model,
            "vectorizer": artifact.vectorizer,
            "accuracy": artifact.accuracy,
            "sample_predictions": artifact.sample_predictions,
            "top_features": artifact.top_features,
            "class_report": artifact.class_report,
        },
        model_path,
    )
    return model_path


def load_artifact(model_path: Path) -> dict[str, object]:
    return joblib.load(model_path)


def predict_category(artifact: dict[str, object], record: dict[str, object]) -> str:
    model = artifact["model"]
    vectorizer = artifact["vectorizer"]
    matrix = vectorizer.transform([_record_features(record)])
    return str(model.predict(matrix)[0])


def explain_prediction(artifact: dict[str, object], record: dict[str, object]) -> list[str]:
    vectorizer = artifact["vectorizer"]
    model = artifact["model"]
    feature_names = vectorizer.get_feature_names_out()
    active_features = _record_features(record)
    ranked = []
    for feature, importance in zip(feature_names, model.feature_importances_, strict=False):
        if importance > 0 and (
            feature in active_features
            or feature == f"jenis={record['jenis']}"
            or feature.startswith(f"jenis={record['jenis']}")
        ):
            ranked.append(f"{feature} ({importance:.3f})")
    if not ranked:
        ranked = [f"{feature['feature']} ({feature['importance']:.3f})" for feature in artifact["top_features"][:5]]
    return ranked[:5]
