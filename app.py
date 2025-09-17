import streamlit as st
import pandas as pd
import plotly.express as px

# Setup halaman
st.set_page_config(page_title="Dashboard Terminal Barang Internasional", layout="wide")
st.title("📊 Dashboard Terminal Barang Internasional")

# Upload file Excel
uploaded_file = st.file_uploader("Unggah file Excel", type=["xlsx"])
if uploaded_file:
    # Baca data
    df = pd.read_excel(uploaded_file, sheet_name="Sheet1")

    # Bersihkan baris kosong
    df = df.dropna(how="all").reset_index(drop=True)

    # Konversi kolom tanggal
    if "Update Progres Tindak Lanjut" in df.columns:
        df["Update Progres Tindak Lanjut"] = pd.to_datetime(df["Update Progres Tindak Lanjut"], errors="coerce")
    if "Update Progres Tindak Lanjut.1" in df.columns:
        df["Update Progres Tindak Lanjut.1"] = pd.to_datetime(df["Update Progres Tindak Lanjut.1"], errors="coerce")

    # Sidebar filter
    st.sidebar.header("🔎 Filter")
    selected_status = st.sidebar.multiselect(
        "Pilih Status Operasional TBI:",
        options=df["Status Operasional TBI"].dropna().unique(),
        default=df["Status Operasional TBI"].dropna().unique()
    )

    selected_progress = st.sidebar.multiselect(
        "Pilih Status Pemenuhan Persyaratan:",
        options=df["Selesai/Belum Selesai"].dropna().unique(),
        default=df["Selesai/Belum Selesai"].dropna().unique()
    )

    selected_tbi = st.sidebar.multiselect(
        "Pilih Terminal Barang Internasional:",
        options=df["Nama Terminal Barang Internasional (TBI)"].dropna().unique(),
        default=df["Nama Terminal Barang Internasional (TBI)"].dropna().unique()
    )

    # Terapkan filter
    df_filtered = df[
        (df["Status Operasional TBI"].isin(selected_status)) &
        (df["Selesai/Belum Selesai"].isin(selected_progress)) &
        (df["Nama Terminal Barang Internasional (TBI)"].isin(selected_tbi))
    ]

    # ======================
    # 📌 Summary Metrics
    # ======================
    st.markdown("### 📦 Ringkasan Data")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total TBI", df_filtered["Nama Terminal Barang Internasional (TBI)"].nunique())

    with col2:
        beroperasi = df_filtered[df_filtered["Status Operasional TBI"].str.contains("Operasi", case=False, na=False)]
        st.metric("TBI Beroperasi", beroperasi["Nama Terminal Barang Internasional (TBI)"].nunique())

    with col3:
        selesai = df_filtered[df_filtered["Selesai/Belum Selesai"].str.contains("Selesai", case=False, na=False)]
        st.metric("Progres Selesai", selesai["Nama Terminal Barang Internasional (TBI)"].nunique())

    with col4:
        belum = df_filtered[df_filtered["Selesai/Belum Selesai"].str.contains("Belum", case=False, na=False)]
        st.metric("Progres Belum Selesai", belum["Nama Terminal Barang Internasional (TBI)"].nunique())

    # ======================
    # 📌 Pie Charts
    # ======================
    col1, col2 = st.columns(2)

    with col1:
        fig_status = px.pie(
            df_filtered,
            names="Status Operasional TBI",
            title="Distribusi Status Operasional TBI",
            hole=0.4
        )
        st.plotly_chart(fig_status, use_container_width=True)

    with col2:
        fig_progress = px.pie(
            df_filtered,
            names="Selesai/Belum Selesai",
            title="Progres Pemenuhan Persyaratan",
            hole=0.4
        )
        st.plotly_chart(fig_progress, use_container_width=True)

    # ======================
    # 📌 Tren Progres
    # ======================
    st.markdown("### 📈 Tren Update Progres per TBI")

    if "Update Progres Tindak Lanjut" in df.columns:
        df_trend = df_filtered.copy()
        df_trend = df_trend.melt(
            id_vars=["Nama Terminal Barang Internasional (TBI)"],
            value_vars=["Update Progres Tindak Lanjut", "Update Progres Tindak Lanjut.1"],
            var_name="Jenis Update",
            value_name="Tanggal Update"
        )
        df_trend = df_trend.dropna(subset=["Tanggal Update"])

        if not df_trend.empty:
            if len(selected_tbi) == 1:
                # Line chart jika hanya 1 TBI dipilih
                fig_trend = px.line(
                    df_trend.sort_values("Tanggal Update"),
                    x="Tanggal Update",
                    y="Jenis Update",
                    markers=True,
                    title=f"Timeline Update Progres - {selected_tbi[0]}"
                )
            else:
                # Scatter plot jika lebih dari 1 TBI
                fig_trend = px.scatter(
                    df_trend,
                    x="Tanggal Update",
                    y="Nama Terminal Barang Internasional (TBI)",
                    color="Jenis Update",
                    title="Timeline Update Progres TBI",
                    symbol="Jenis Update"
                )

            st.plotly_chart(fig_trend, use_container_width=True)
        else:
            st.info("Belum ada data tanggal progres untuk divisualisasikan.")

    # ======================
    # 📌 Tabel Data
    # ======================
    st.markdown("### 📋 Tabel Detail")
    st.dataframe(df_filtered, use_container_width=True)

    # Unduh hasil filter
    st.download_button(
        label="💾 Unduh Data Filtered (Excel)",
        data=df_filtered.to_excel(index=False, engine='openpyxl'),
        file_name="data_filtered.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

else:
    st.info("Silakan unggah file Excel terlebih dahulu.")
