from __future__ import annotations

import pandas as pd

from .chatbot import normalize_file_type


def build_summary(dataframe: pd.DataFrame) -> dict[str, object]:
    normalized_types = dataframe.apply(lambda row: normalize_file_type(row.get("jenis"), row.get("nama_file")), axis=1)
    return {
        "total_files": int(len(dataframe)),
        "total_photos": int((normalized_types == "Foto").sum()),
        "total_documents": int((normalized_types == "Dokumen").sum()),
        "category_counts": dataframe["kategori"].value_counts().sort_index().to_dict(),
        "year_counts": dataframe["tahun"].value_counts().sort_index().to_dict(),
        "type_counts": normalized_types.value_counts().sort_index().to_dict(),
    }
