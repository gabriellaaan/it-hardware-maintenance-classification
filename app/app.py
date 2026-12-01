import streamlit as st
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import seaborn as sns

# Load data
df = pd.read_csv('/content/drive/MyDrive/Zona_3_Final_Akhir.csv')
df.columns = df.columns.str.strip().str.lower()  # Normalize column names

# Rename columns for display
df = df.rename(columns={'klasifikasi_manual': 'Klasifikasi', 'kanwil': 'Kanwil'})

# Replace 'MANADO' with 'Manado' in the 'Kanwil' column
df['Kanwil'] = df['Kanwil'].replace('MANADO', 'Manado')

def color(df: pd.DataFrame):
    html = """
    <style>
    .custom-table {
        border-collapse: separate;
        border-spacing: 0;
        width: 100%;
        font-family: Arial, sans-serif;
        border: 1px solid #ddd;
        border-radius: 8px; /* Rounded corners */
        overflow: hidden;    /* Ensure rounding works */
    }
    .custom-table th {
        background-color: #2c3e50;
        color: white;
        padding: 8px;
        text-align: center;
        border-bottom: 1px solid #ddd;
    }
    .custom-table td {
        background-color: #f2f2f2;
        color: black;
        padding: 8px;
        text-align: center;
        border-bottom: 1px solid #ddd;
    }
    </style>
    <table class="custom-table">
        <thead><tr>
    """

    for col in df.columns:
        html += f"<th>{col}</th>"
    html += "</tr></thead><tbody>"

    for row in df.itertuples(index=False):
        html += "<tr>" + "".join(f"<td>{val}</td>" for val in row) + "</tr>"

    html += "</tbody></table>"
    st.markdown(html, unsafe_allow_html=True)

# Sidebar filters
st.sidebar.header("🔎 Filter Data")

# Define column names based on df before filtering
wilayah_col = 'Kanwil' if 'Kanwil' in df.columns else df.columns[0]
kuartal_col = 'kuartal_permintaan' if 'kuartal_permintaan' in df.columns else (
    'kuartal_pemenuhan' if 'kuartal_pemenuhan' in df.columns else df.columns[1]
)
jenis_perangkat_col = 'kategori_perangkat' if 'kategori_perangkat' in df.columns else df.columns[2]
klasifikasi_col_internal = 'klasifikasi_manual' if 'klasifikasi_manual' in df.columns else df.columns[3] # Use original for filtering if renamed
klasifikasi_col_display = 'Klasifikasi' if 'Klasifikasi' in df.columns else df.columns[3] # Use renamed for display and filtering
status_col = 'status_evaluasi' if 'status_evaluasi' in df.columns else df.columns[4] # Check in df first

wilayah_opt = st.sidebar.selectbox("Kantor Wilayah", ['All'] + sorted(df[wilayah_col].dropna().unique().tolist()))
kuartal_opt = st.sidebar.selectbox("Kuartal", ['All'] + sorted(df[kuartal_col].dropna().astype(str).unique().tolist()))
jenis_perangkat_opt = st.sidebar.selectbox("Jenis Perangkat", ['All'] + sorted(df[jenis_perangkat_col].dropna().unique().tolist()))
jenis_maint_opt = st.sidebar.selectbox("Jenis Maintenance", ['All'] + sorted(df[klasifikasi_col_display].dropna().unique().tolist()))
status_opt = st.sidebar.selectbox("Status", ['All'] + sorted(df[status_col].dropna().unique().tolist()))

# Filter data
filtered = df.copy()
if wilayah_opt != 'All':
    filtered = filtered[filtered[wilayah_col] == wilayah_opt]
if kuartal_opt != 'All':
    filtered = filtered[filtered[kuartal_col].astype(str) == kuartal_opt]
if jenis_perangkat_opt != 'All':
    filtered = filtered[filtered[jenis_perangkat_col] == jenis_perangkat_opt]
if jenis_maint_opt != 'All':
    filtered = filtered[filtered[klasifikasi_col_display] == jenis_maint_opt]
if status_opt != 'All':
    filtered = filtered[filtered[status_col] == status_opt]

# Warna konsisten untuk status (define after filtering)
status_unique = filtered[status_col].dropna().unique()
palette = sns.color_palette("Set2", len(status_unique))
status_colors = dict(zip(status_unique, palette))

# Define PM/CM colors (ensure this is defined before use)
colors_pmcm = {
    'PM': '#1F6269',   # biru-hijau
    'CM': '#B1612A'    # jingga
}

# Title
st.title("📊 Dashboard Maintenance Perangkat")

# KPI Cards
st.subheader("📌 KPI Ringkasan")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Kantor Cabang", filtered['kanca'].nunique() if 'kanca' in filtered.columns else 0)
col2.metric("Unit Kerja", filtered['unit_kerja'].nunique() if 'unit_kerja' in filtered.columns else 0)
col3.metric("Jumlah Permintaan", filtered.shape[0])
col4.metric("Jenis Perangkat", filtered[jenis_perangkat_col].nunique())

# 1. Rincian jenis maintenance per wilayah (tabel)
st.subheader("📋 Rincian Jenis Maintenance per Wilayah dan Kategori Perangkat")
if wilayah_col in filtered.columns and jenis_perangkat_col in filtered.columns and klasifikasi_col_display in filtered.columns:
    # Using pivot_table for clearer structure definition
    jenis_maintenance_table = filtered.pivot_table(
        index=[wilayah_col, jenis_perangkat_col],
        columns=klasifikasi_col_display,
        values='asset_id', # Assuming 'asset_id' is a suitable column to count
        aggfunc='count',
        fill_value=0
    )
    # Rename the index level at position 1 (which should be 'kategori_perangkat') to 'Kategori Perangkat'
    jenis_maintenance_table.index = jenis_maintenance_table.index.rename('Kategori Perangkat', level=1)

    # Define the desired column order
    desired_column_order = ['PM', 'CM']
    # Reindex columns to ensure the desired order, adding missing columns if any (with fill_value 0)
    # Ensure only columns that actually exist in the table are reindexed
    existing_columns = [col for col in desired_column_order if col in jenis_maintenance_table.columns]
    jenis_maintenance_table = jenis_maintenance_table.reindex(columns=existing_columns, fill_value=0)
    jenis_maintenance_table = jenis_maintenance_table.reset_index()
    color(jenis_maintenance_table)

# 2. Rincian status maintenance per wilayah (tabel)
st.subheader("📋 Rincian Status Maintenance per Wilayah")
# Use the renamed columns for grouping
if wilayah_col in filtered.columns and status_col in filtered.columns and klasifikasi_col_display in filtered.columns:
    status_table = filtered.groupby([wilayah_col, klasifikasi_col_display, status_col]).size().unstack(fill_value=0)
    status_table = status_table.reset_index()

    # Display the DataFrame without styling for now to ensure correct structure
    color(status_table)

# 3. Perbandingan jenis maintenance (pie chart PM vs CM)
st.subheader("📈 Perbandingan Jenis Maintenance")
if klasifikasi_col_display in filtered.columns:
    fig1, ax1 = plt.subplots()
    vc_pmcm = filtered[klasifikasi_col_display].value_counts()
    colors_pmcm_plot = [colors_pmcm.get(k, '#cccccc') for k in vc_pmcm.index] # Use the updated colors_pmcm
    ax1.pie(vc_pmcm, labels=vc_pmcm.index, autopct='%1.1f%%', startangle=90, colors=colors_pmcm_plot)
    ax1.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
    ax1.set_title("Perbandingan Preventive vs Corrective")
    st.pyplot(fig1)

# 4. Jenis maintenance per wilayah (Bar chart maintenance per wilayah) - Updated to show PM vs CM per region
st.subheader("🏢 Jenis Maintenance per Wilayah")
if wilayah_col in filtered.columns and klasifikasi_col_display in filtered.columns:
    fig2, ax2 = plt.subplots(figsize=(12, 6)) # Adjust figsize as needed
    sns.countplot(
        data=filtered,
        x=wilayah_col,
        hue=klasifikasi_col_display,
        palette=colors_pmcm, # Use the defined colors
        ax=ax2
    )
    ax2.set_ylabel("Jumlah Permintaan")
    ax2.set_xlabel(wilayah_col)
    ax2.set_title("Jumlah Permintaan Maintenance per Wilayah berdasarkan Jenis Maintenance")
    ax2.tick_params(axis='x', rotation=45) # Rotate labels for readability
    plt.tight_layout()
    st.pyplot(fig2)

# 5. Kategori perangkat per jenis maintenance (Stacked bar chart)
st.subheader("📈 Kategori Perangkat per Jenis Maintenance")
if jenis_perangkat_col in filtered.columns and klasifikasi_col_display in filtered.columns:
    # Group data for stacked bar chart
    stacked_data = filtered.groupby([jenis_perangkat_col, klasifikasi_col_display]).size().unstack(fill_value=0)

    # Calculate total for sorting and sort
    stacked_data['Total'] = stacked_data.sum(axis=1)
    stacked_data = stacked_data.sort_values('Total', ascending=False).drop('Total', axis=1)

    # Define PM/CM colors (ensure this is defined before use)
    colors_pmcm_plot_stacked = [colors_pmcm.get(col, '#cccccc') for col in stacked_data.columns] # Use the updated colors_pmcm

    fig_stacked, ax_stacked = plt.subplots(figsize=(12, 6)) # Adjust figsize as needed
    stacked_data.plot(kind='bar', stacked=True, ax=ax_stacked, color=colors_pmcm_plot_stacked)
    ax_stacked.set_ylabel("Jumlah Permintaan")
    ax_stacked.set_xlabel("Kategori Perangkat")
    ax_stacked.set_title("Jumlah Permintaan Maintenance per Kategori Perangkat dan Jenis Maintenance")
    ax_stacked.tick_params(axis='x', rotation=45) # Rotate labels for readability
    plt.tight_layout()
    st.pyplot(fig_stacked)

# 6. Perbandingan status maintenance (Pie chart: status maintenance)
st.subheader("🔍 Perbandingan Status Maintenance")
if status_col in filtered.columns:
    fig6, ax6 = plt.subplots()
    vc_status = filtered[status_col].value_counts()
    ax6.pie(vc_status, labels=vc_status.index, autopct='%1.1f%%', startangle=90, colors=[status_colors.get(k, 'gray') for k in vc_status.index])
    ax6.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
    ax6.set_title("Perbandingan Status Maintenance")
    st.pyplot(fig6)

# 7. Perbandingan status maintenance per jenis maintenance (Bar chart status berdasarkan PM/CM)
st.subheader("📊 Perbandingan Status Maintenance per Jenis Maintenance")
if klasifikasi_col_display in filtered.columns and status_col in filtered.columns:
    fig3, ax3 = plt.subplots()
    sns.countplot(
        data=filtered,
        x=klasifikasi_col_display,
        hue=status_col,
        palette=status_colors,
        ax=ax3
    )
    ax3.set_ylabel("Jumlah")
    ax3.set_title("Jumlah Permintaan Maintenance per Jenis dan Status Maintenace")
    st.pyplot(fig3)

# 8. Status maintenance per wilayah (Bar chart status per wilayah)
st.subheader("📌 Status Maintenance per Wilayah")
if wilayah_col in filtered.columns and status_col in filtered.columns:
    fig4, ax4 = plt.subplots()
    sns.countplot(
        data=filtered,
        x=wilayah_col,
        hue=status_col,
        palette=status_colors,
        ax=ax4
    )
    ax4.set_ylabel("Jumlah")
    ax4.set_xlabel(wilayah_col) # Corrected x-axis label
    ax4.tick_params(axis='x', rotation=45)  # <- Label horizontal (rata) - Increased rotation for potentially long labels
    ax4.set_title("Status Maintenance per Wilayah")
    plt.tight_layout()
    st.pyplot(fig4)

# 9. Perbandingan permintaan dan pemenuhan per kuartal (Grouped bar chart: permintaan vs pemenuhan per kuartal)
st.subheader("📆 Perbandingan Permintaan dan Pemenuhan per Kuartal")
if kuartal_col in filtered.columns and status_col in filtered.columns:
    df_q = filtered.groupby([kuartal_col, status_col]).size().unstack(fill_value=0)
    fig5, ax5 = plt.subplots()
    colors = [status_colors.get(col, 'gray') for col in df_q.columns]
    df_q.plot(kind='bar', stacked=False, ax=ax5, color=colors)
    ax5.set_ylabel("Jumlah")
    ax5.set_title("Permintaan vs Pemenuhan per Kuartal")
    ax5.tick_params(axis='x', rotation=45)  # <- Label horizontal
    plt.tight_layout()
    st.pyplot(fig5)

# Integrasi Prediksi
st.subheader("🔮 Prediksi Jenis Maintenance")

# Input fields for all features
brand_input = st.selectbox(
    "Brand Perangkat",
    sorted(df['brand'].dropna().unique().tolist()),
    help="Pilih brand perangkat."
)

kategori_perangkat_input = st.selectbox(
    "Kategori Perangkat",
    sorted(df['kategori_perangkat'].dropna().unique().tolist()),
    help="Pilih kategori perangkat."
)

umur = float(st.text_input(
    "Umur Perangkat (Tahun)", "0",
    help="Masukkan usia perangkat dalam tahun. Contoh: 2.5"
))

waktu = float(st.text_input(
    "Waktu Tunggu (Hari)", "0",
    help="Masukkan jumlah hari antara permintaan dan pemenuhan. Contoh: 10"
))

keterangan_input = st.selectbox(
    "Keterangan",
    sorted(df['keterangan'].dropna().unique().tolist()), # Use the actual categories from your data
    help="Pilih alasan utama pengajuan maintenance."
)

if st.button("Prediksi"):
    try:
        # Load model dan komponen (gunakan model yang dilatih dengan data asli)
        rf_model = joblib.load('models/rf_with_ket.pkl') # Assuming you saved this model
        le_ket = joblib.load('models/le_keterangan.pkl') # Assuming you saved this encoder
        le_out = joblib.load('models/le_output.pkl') # Assuming you saved this encoder
        imp = joblib.load('models/imputer_rf.pkl') # Assuming you saved this imputer
        le_brd = joblib.load('models/le_brand.pkl') # Assuming you saved this encoder
        le_prgkt = joblib.load('models/le_kategori_perangkat.pkl') # Assuming you saved this encoder

        xgb_model = joblib.load('models/xgb_with_ket.pkl') # Assuming you saved this model
        imp_xgb = joblib.load('models/imputer_xgb.pkl') # Assuming you saved this imputer
        le_out_xgb = joblib.load('models/le_output_xgb.pkl') # Corrected: Load the encoder, not reassign with prediction
        le_brd_xgb = joblib.load('models/le_brand_xgb.pkl') # Assuming you saved this encoder
        le_prgkt_xgb = joblib.load('models/le_kategori_perangkat_xgb.pkl') # Assuming you saved this encoder

        if None in [le_ket, imp, imp_xgb, le_out, le_out_xgb, le_brd, le_prgkt, le_brd_xgb, le_prgkt_xgb]:
            raise ValueError("Model encoder atau imputer belum diinisialisasi dengan benar.")

        # Encoding categorical inputs
        encoded_ket = le_ket.transform([keterangan_input])[0]
        encoded_brand_rf = le_brd.transform([brand_input])[0]
        encoded_prgkt_rf = le_prgkt.transform([kategori_perangkat_input])[0]
        encoded_brand_xgb = le_brd_xgb.transform([brand_input])[0]
        encoded_prgkt_xgb = le_prgkt_xgb.transform([kategori_perangkat_input])[0]


        # Prepare input for RF model (brand_encoded, prgkt_encoded, umur_perangkat, waktu_tunggu, keterangan_encoded)
        X_input_rf = imp.transform([[encoded_brand_rf, encoded_prgkt_rf, umur, waktu, encoded_ket]])

        # Prepare input for XGBoost model (brand_encoded, prgkt_encoded, umur_perangkat, waktu_tunggu, keterangan_encoded)
        X_input_xgb = imp_xgb.transform([[encoded_brand_xgb, encoded_prgkt_xgb, umur, waktu, encoded_ket]])


        # Prediksi
        pred_rf = rf_model.predict(X_input_rf)
        pred_xgb = xgb_model.predict(X_input_xgb)

        pred_label_rf = le_out.inverse_transform(pred_rf)[0]
        pred_label_xgb = le_out_xgb.inverse_transform(pred_xgb)[0]

        # Hasil
        st.success(f"Prediksi Random Forest: **{pred_label_rf}**")
        st.success(f"Prediksi XGBoost: **{pred_label_xgb}**")

        # Ringkasan & Interpretasi
        with st.info("📌 Ringkasan Input & Interpretasi", icon="📌"):
            st.markdown(f"""
            ### 🔍 Input Pengguna
            - **Brand Perangkat:** {brand_input}
            - **Kategori Perangkat:** {kategori_perangkat_input}
            - **Umur Perangkat:** {umur} tahun
            - **Waktu Tunggu:** {waktu} hari
            - **Keterangan:** {keterangan_input}

            ### 🔮 Hasil Prediksi
            - **Random Forest:** {pred_label_rf}
            - **XGBoost:** {pred_label_xgb}

            ### 📝 Kesimpulan
            {'✅ Kedua model memberikan hasil yang konsisten. Anda dapat lebih yakin terhadap prediksi ini.'
            if pred_label_rf == pred_label_xgb
            else '⚠️ Hasil prediksi dari kedua model berbeda. Pertimbangkan analisis lanjutan atau evaluasi kondisi perangkat lebih mendalam.'}
           """)
    except Exception as e:
        st.error(f"Gagal memuat model atau melakukan prediksi: {e}")