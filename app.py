import streamlit as st
import pandas as pd
import plotly.express as px
import io

st.set_page_config(page_title="Dashboard Terminal Barang Internasional",
                   layout="wide")

st.title("📊 Dashboard Terminal Barang Internasional")

# Upload Excel
uploaded_file = st.file_uploader("Unggah file Excel", type=["xlsx"])

if uploaded_file:
    try:
        df = pd.read_excel(uploaded_file, sheet_name=0, engine="openpyxl")
        st.success("✅ File berhasil dibaca!")

        # --- Sidebar filter ---
        st.sidebar.header("🔎 Filter Data")

        # Buat dropdown filter (opsional tergantung kolom yang ada di Excel)
        filters = {}
        for col in df.select_dtypes(include="object").columns:
            options = df[col].dropna().unique()
            selected = st.sidebar.multiselect(f"Pilih {col}", options, default=options)
            filters[col] = selected

        # Terapkan filter
        df_filtered = df.copy()
        for col, selected in filters.items():
            df_filtered = df_filtered[df_filtered[col].isin(selected)]

        st.subheader("📋 Tabel Data")
        st.dataframe(df_filtered, use_container_width=True)

        # --- Chart ---
        st.subheader("📈 Visualisasi Data")

        # Pie chart untuk salah satu kolom kategori
        if len(df_filtered.columns) > 1:
            col_category = st.selectbox("Pilih kolom kategori untuk Pie Chart",
                                        df_filtered.select_dtypes(include="object").columns)
            fig_pie = px.pie(df_filtered, names=col_category,
                             title=f"Distribusi berdasarkan {col_category}")
            st.plotly_chart(fig_pie, use_container_width=True)

        # --- Download hasil filter ---
        if not df_filtered.empty:
            output = io.BytesIO()
            df_filtered.to_excel(output, index=False, engine="openpyxl")
            output.seek(0)

            st.download_button(
                label="📥 Download data Excel",
                data=output,
                file_name="data_filtered.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

    except Exception as e:
        st.error(f"❌ Gagal membaca file: {e}")
else:
    st.info("Silakan unggah file Excel untuk mulai.")


