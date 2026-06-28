from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from smart_archive.analytics import build_summary
from smart_archive.bootstrap import ensure_project_assets
from smart_archive.chatbot import normalize_file_type, search_archives
from smart_archive.config import APP_NAME, CSV_PATH, DB_PATH, DEFAULT_TOP_RESULTS, MODEL_PATH
from smart_archive.database import load_dataframe
from smart_archive.drive_settings import load_drive_settings, save_drive_settings
from smart_archive.model import explain_prediction, load_artifact


def ensure_assets() -> None:
    ensure_project_assets()


def apply_theme() -> None:
    st.markdown(
        """
        <style>
        :root {
            --archive-ink: #172026;
            --archive-muted: #5c6872;
            --archive-line: #d7dde2;
            --archive-paper: #fbfcf8;
            --archive-green: #2f6f5e;
            --archive-gold: #b7791f;
            --archive-blue: #315f8c;
            --archive-red: #9b2c2c;
        }

        .stApp {
            background:
                linear-gradient(135deg, rgba(47, 111, 94, 0.10), transparent 28%),
                linear-gradient(315deg, rgba(183, 121, 31, 0.12), transparent 30%),
                var(--archive-paper);
            color: var(--archive-ink);
        }

        [data-testid="stSidebar"] {
            background: #f1f5ef;
            border-right: 1px solid var(--archive-line);
        }

        [data-testid="stSidebar"] * {
            color: var(--archive-ink);
        }

        .archive-title {
            font-family: Georgia, 'Times New Roman', serif;
            font-size: clamp(2rem, 4vw, 3.4rem);
            line-height: 1.08;
            margin: 0 0 0.35rem 0;
            color: var(--archive-ink);
        }

        .archive-subtitle {
            max-width: 880px;
            color: var(--archive-muted);
            font-size: 1.02rem;
            margin-bottom: 1.4rem;
        }

        .section-panel {
            border: 1px solid var(--archive-line);
            background: rgba(255, 255, 255, 0.74);
            border-radius: 8px;
            padding: 1rem 1.1rem;
            margin: 0.85rem 0 1rem 0;
        }

        .status-bar {
            display: flex;
            gap: 0.65rem;
            flex-wrap: wrap;
            align-items: center;
            margin: 0.75rem 0 1rem 0;
        }

        .status-pill {
            border: 1px solid var(--archive-line);
            border-radius: 999px;
            padding: 0.35rem 0.7rem;
            background: rgba(255, 255, 255, 0.82);
            color: var(--archive-muted);
            font-size: 0.88rem;
        }

        .status-pill strong {
            color: var(--archive-ink);
        }

        .archive-strip {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.75rem;
            margin: 1rem 0 1.4rem 0;
        }

        .archive-chip {
            border: 1px solid var(--archive-line);
            border-left: 4px solid var(--archive-green);
            background: rgba(255, 255, 255, 0.72);
            padding: 0.85rem 0.95rem;
            border-radius: 8px;
            min-height: 86px;
        }

        .archive-chip strong {
            display: block;
            font-size: 1.45rem;
            line-height: 1.1;
            color: var(--archive-ink);
        }

        .archive-chip span {
            display: block;
            margin-top: 0.35rem;
            color: var(--archive-muted);
            font-size: 0.9rem;
        }

        .result-card {
            border: 1px solid var(--archive-line);
            background: rgba(255, 255, 255, 0.80);
            border-radius: 8px;
            padding: 0.95rem;
            margin-bottom: 0.75rem;
            transition: border-color 140ms ease, transform 140ms ease;
        }

        .result-card:hover {
            border-color: var(--archive-green);
            transform: translateY(-1px);
        }

        .result-title {
            font-weight: 700;
            color: var(--archive-ink);
            margin-bottom: 0.35rem;
        }

        .result-meta {
            color: var(--archive-muted);
            font-size: 0.9rem;
        }

        .result-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 0.35rem;
            margin: 0.55rem 0;
        }

        .result-tag {
            border-radius: 999px;
            background: #edf4ef;
            color: #245645;
            padding: 0.18rem 0.52rem;
            font-size: 0.78rem;
        }

        .drive-link {
            display: inline-block;
            margin-top: 0.35rem;
            color: var(--archive-blue);
            font-weight: 700;
            text-decoration: none;
        }

        .drive-link:hover {
            text-decoration: underline;
        }

        .stButton > button, .stDownloadButton > button {
            border-radius: 8px;
            border: 1px solid var(--archive-green);
            background: var(--archive-green);
            color: white;
        }

        .stTextInput input, .stSelectbox div[data-baseweb="select"] {
            border-radius: 8px;
        }

        div[data-testid="stDataFrame"] {
            border: 1px solid var(--archive-line);
            border-radius: 8px;
            overflow: hidden;
        }

        @media (max-width: 900px) {
            .archive-strip {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }

        @media (max-width: 560px) {
            .archive-strip {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def load_dataset() -> pd.DataFrame:
    return pd.read_csv(CSV_PATH)


@st.cache_data(show_spinner=False)
def load_archive() -> pd.DataFrame:
    return load_dataframe(DB_PATH)


@st.cache_resource(show_spinner=False)
def load_model_bundle() -> dict[str, object]:
    return load_artifact(MODEL_PATH)


def clear_app_cache() -> None:
    load_dataset.clear()
    load_archive.clear()
    load_model_bundle.clear()


def sync_drive_and_refresh(folder_link: str, folder_name: str) -> pd.DataFrame:
    from smart_archive.drive_sync import sync_google_drive

    synced_dataframe = sync_google_drive(folder_link, folder_name=folder_name)
    save_drive_settings(folder_link, folder_name)
    clear_app_cache()
    return synced_dataframe


def detect_data_source(dataframe: pd.DataFrame) -> str:
    if dataframe.empty:
        return "Kosong"
    links = dataframe["link_drive"].fillna("").astype(str)
    folders = dataframe["folder"].fillna("").astype(str)
    if links.str.contains("docs.google.com|drive.google.com", case=False, regex=True).any() and not folders.str.contains("GoogleDrive/", case=False, regex=False).any():
        return "Google Drive asli"
    if folders.str.contains("Arsip Google Drive|Google Drive", case=False, regex=True).any() and not folders.str.contains("GoogleDrive/", case=False, regex=False).any():
        return "Google Drive asli"
    return "Dataset demo lokal"


def render_metrics(summary: dict[str, object]) -> None:
    st.markdown(
        f"""
        <div class="archive-strip">
            <div class="archive-chip"><strong>{summary["total_files"]}</strong><span>Total file arsip</span></div>
            <div class="archive-chip"><strong>{summary["total_photos"]}</strong><span>Foto kegiatan</span></div>
            <div class="archive-chip"><strong>{summary["total_documents"]}</strong><span>Dokumen resmi</span></div>
            <div class="archive-chip"><strong>{len(summary["category_counts"])}</strong><span>Kategori klasifikasi</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(f'<h1 class="archive-title">{APP_NAME}</h1>', unsafe_allow_html=True)
    st.markdown(
        """
        <p class="archive-subtitle">
        Sistem demo akademik untuk mengelola metadata Google Drive, mengklasifikasikan arsip
        dengan Decision Tree, dan mencari foto atau dokumen melalui chatbot bahasa alami.
        </p>
        """,
        unsafe_allow_html=True,
    )


def render_source_banner(dataframe: pd.DataFrame) -> None:
    source = detect_data_source(dataframe)
    latest_upload = "-"
    if not dataframe.empty and "tanggal_upload" in dataframe:
        latest_upload = str(dataframe["tanggal_upload"].max())

    summary = build_summary(dataframe) if not dataframe.empty else {"total_photos": 0, "total_documents": 0}
    task_status = "Memenuhi tugas" if summary["total_photos"] >= 50 and summary["total_documents"] >= 50 else "Perlu tambah data"
    source_color = "#2f6f5e" if source == "Google Drive asli" else "#b7791f"
    st.markdown(
        f"""
        <div class="status-bar">
            <span class="status-pill"><strong>Sumber:</strong> <span style="color:{source_color}">{html.escape(source)}</span></span>
            <span class="status-pill"><strong>Total:</strong> {len(dataframe)} file</span>
            <span class="status-pill"><strong>Foto:</strong> {summary["total_photos"]}</span>
            <span class="status-pill"><strong>Dokumen:</strong> {summary["total_documents"]}</span>
            <span class="status-pill"><strong>Status:</strong> {task_status}</span>
            <span class="status-pill"><strong>Update:</strong> {html.escape(latest_upload)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_result_card(record: dict[str, object]) -> None:
    file_name = html.escape(str(record.get("nama_file", "-")))
    jenis = html.escape(normalize_file_type(record.get("jenis"), record.get("nama_file")))
    kategori = html.escape(str(record.get("kategori", "-")))
    tahun = html.escape(str(record.get("tahun", "-")))
    folder = html.escape(str(record.get("folder", "-")))
    link_drive = html.escape(str(record.get("link_drive", "#")))
    keyword = html.escape(str(record.get("keyword", ""))[:140])

    st.markdown(
        f"""
        <div class="result-card">
            <div class="result-title">{file_name}</div>
            <div class="result-tags">
                <span class="result-tag">{jenis}</span>
                <span class="result-tag">{kategori}</span>
                <span class="result-tag">{tahun}</span>
            </div>
            <div class="result-meta">{folder}</div>
            <div class="result-meta">Keyword: {keyword}</div>
            <a class="drive-link" href="{link_drive}" target="_blank">Buka di Google Drive</a>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard(dataframe: pd.DataFrame) -> None:
    st.subheader("Dashboard Arsip")
    render_source_banner(dataframe)
    summary = build_summary(dataframe)
    render_metrics(summary)

    chart_tab, data_tab = st.tabs(["Statistik", "Preview Data"])
    with chart_tab:
        left, right = st.columns(2)
        with left:
            st.markdown("### Statistik Kategori")
            st.bar_chart(dataframe["kategori"].value_counts().sort_index())
        with right:
            st.markdown("### Distribusi Tahun")
            st.bar_chart(dataframe["tahun"].value_counts().sort_index())

    with data_tab:
        st.markdown("### Arsip Terbaru")
        st.dataframe(dataframe.head(15), use_container_width=True, hide_index=True)


def render_chatbot(dataframe: pd.DataFrame) -> None:
    st.subheader("Chatbot Pencarian")
    render_source_banner(dataframe)
    st.caption("Coba query luas seperti `foto`, `dokumen`, `foto whatsapp`, atau query spesifik seperti `proposal ramadhan`.")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    quick_queries = [
        "foto",
        "dokumen",
        "foto whatsapp",
        "Cari foto wisuda",
        "Cari proposal ramadhan",
        "Cari sertifikat juara",
        "Cari laporan tahun 2026",
    ]
    selected_query = st.segmented_control("Contoh cepat", quick_queries, selection_mode="single")
    default_query = selected_query or ""

    with st.form("chatbot_search_form"):
        query = st.text_input("Masukkan pertanyaan", value=default_query, placeholder="Contoh: foto, foto whatsapp, laporan 2026")
        top_n = st.slider("Jumlah hasil maksimal", min_value=5, max_value=100, value=min(max(DEFAULT_TOP_RESULTS * 2, 10), 100), step=5)
        submitted = st.form_submit_button("Cari Arsip", type="primary")

    if submitted and query.strip():
        result = search_archives(dataframe, query, top_n=top_n)
        st.session_state.chat_history.insert(0, result)

    for item in st.session_state.chat_history[:6]:
        st.markdown(f"**Pertanyaan:** {item.query}")
        st.info(item.message)
        if item.records:
            for record in item.records[:5]:
                render_result_card(record)
            with st.expander(f"Lihat tabel hasil lengkap ({len(item.records)} file)"):
                st.dataframe(pd.DataFrame(item.records), use_container_width=True, hide_index=True)
        st.divider()


def render_dataset(dataframe: pd.DataFrame) -> None:
    st.subheader("Dataset Metadata")
    render_source_banner(dataframe)
    col1, col2, col3 = st.columns(3)
    jenis_filter = col1.selectbox("Filter Jenis", ["Semua"] + sorted(dataframe["jenis"].unique().tolist()))
    kategori_filter = col2.selectbox("Filter Kategori", ["Semua"] + sorted(dataframe["kategori"].unique().tolist()))
    year_options = ["Semua"] + sorted(dataframe["tahun"].unique().tolist())
    tahun_filter = col3.selectbox("Filter Tahun", year_options)

    filtered = dataframe.copy()
    if jenis_filter != "Semua":
        filtered = filtered[filtered["jenis"] == jenis_filter]
    if kategori_filter != "Semua":
        filtered = filtered[filtered["kategori"] == kategori_filter]
    if tahun_filter != "Semua":
        filtered = filtered[filtered["tahun"] == tahun_filter]

    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.download_button(
        "Unduh CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="dataset_arsip_filtered.csv",
        mime="text/csv",
    )


def render_model_page(dataframe: pd.DataFrame) -> None:
    st.subheader("Model AI Decision Tree")
    render_source_banner(dataframe)
    artifact = load_model_bundle()

    col1, col2 = st.columns(2)
    col1.metric("Akurasi", f"{artifact['accuracy']:.2%}")
    col2.metric("Jumlah Data Latih", len(dataframe))

    st.markdown("### Contoh Prediksi")
    st.dataframe(pd.DataFrame(artifact["sample_predictions"]), use_container_width=True)

    st.markdown("### Fitur Penting Model")
    if artifact["top_features"]:
        st.dataframe(pd.DataFrame(artifact["top_features"]), use_container_width=True)
    else:
        st.write("Belum ada fitur penting yang dominan.")

    st.markdown("### Penjelasan Klasifikasi")
    sample_record = dataframe.iloc[0].to_dict()
    explanation = explain_prediction(artifact, sample_record)
    st.write(f"File contoh: `{sample_record['nama_file']}`")
    st.write("Fitur yang paling berpengaruh:")
    for feature in explanation:
        st.write(f"- {feature}")

    st.markdown("### Classification Report")
    st.json(artifact["class_report"])


def render_about() -> None:
    st.subheader("Tentang Project")
    st.write("Project ini dibuat untuk tugas Pengantar Kecerdasan Buatan dengan fokus Decision Tree, chatbot pencarian, dashboard, SQLite, dan rancangan integrasi Google Drive.")

    st.markdown("### Kesesuaian Penugasan")
    st.write("- Dataset minimal 50 foto dan 50 dokumen")
    st.write("- Klasifikasi memakai Scikit-Learn `DecisionTreeClassifier`")
    st.write("- Pencarian arsip memakai bahasa alami")
    st.write("- Hasil pencarian menampilkan metadata dan tautan Google Drive")
    st.write("- Dashboard menampilkan statistik file, kategori, dan tahun")


def render_drive_guide() -> None:
    st.subheader("Sinkronisasi Google Drive")
    st.write("Gunakan link folder atau folder ID Google Drive. Setelah klik sinkron, aplikasi otomatis memperbarui CSV, SQLite, dan model AI.")
    settings = load_drive_settings()

    with st.form("drive_sync_form"):
        folder_id = st.text_input("Folder ID atau Link Google Drive", value=settings.folder_link)
        folder_name = st.text_input("Nama folder tampil", value=settings.folder_name)
        submitted = st.form_submit_button("Sinkronkan Sekarang", type="primary")

    if submitted:
        if not folder_id.strip():
            st.error("Folder ID wajib diisi.")
        else:
            try:
                with st.spinner("Mengambil metadata dari Google Drive dan melatih ulang model..."):
                    synced_dataframe = sync_drive_and_refresh(folder_id.strip(), folder_name.strip() or "Google Drive")
                st.success(f"Sinkronisasi selesai. {len(synced_dataframe)} file Google Drive aktif di dashboard.")
                st.dataframe(synced_dataframe, use_container_width=True, hide_index=True)
                st.rerun()
            except Exception as exc:
                st.error(f"Sinkronisasi gagal: {exc}")

    st.markdown("### Status File Integrasi")
    st.write(f"- Credential: `{CSV_PATH.parent.parent / 'credentials' / 'service_account.json'}`")
    st.write(f"- Dataset aktif: `{CSV_PATH}`")
    st.write(f"- Database aktif: `{DB_PATH}`")
    st.write(f"- Model aktif: `{MODEL_PATH}`")
    st.info("Setelah sinkronisasi, dashboard, dataset, chatbot, dan model AI membaca data Google Drive yang sama.")


def main() -> None:
    st.set_page_config(page_title=APP_NAME, layout="wide")
    apply_theme()
    ensure_assets()

    dataframe = load_archive()
    render_header()

    menu = st.sidebar.radio("Menu", ["Dashboard", "Chatbot", "Dataset", "Model AI", "Google Drive", "About"])
    st.sidebar.divider()
    st.sidebar.caption("Sumber data")
    st.sidebar.success(detect_data_source(dataframe))
    st.sidebar.caption(f"{len(dataframe)} file aktif")
    settings = load_drive_settings()
    if st.sidebar.button("Sinkronkan Drive"):
        try:
            with st.spinner("Sinkronisasi Google Drive..."):
                sync_drive_and_refresh(settings.folder_link, settings.folder_name)
            st.success("Data Google Drive berhasil disinkronkan.")
            st.rerun()
        except Exception as exc:
            st.error(f"Sinkronisasi gagal: {exc}")
    if st.sidebar.button("Refresh Tampilan"):
        clear_app_cache()
        st.rerun()
    st.sidebar.caption("Gunakan Sinkronkan Drive setelah menambah file di Google Drive.")

    if menu == "Dashboard":
        render_dashboard(dataframe)
    elif menu == "Chatbot":
        render_chatbot(dataframe)
    elif menu == "Dataset":
        render_dataset(dataframe)
    elif menu == "Model AI":
        render_model_page(dataframe)
    elif menu == "Google Drive":
        render_drive_guide()
    else:
        render_about()


if __name__ == "__main__":
    main()
