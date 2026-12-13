from pathlib import Path

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Mall Customers",
    page_icon="🛍️",
    layout="wide"
)

# ---------- Membaca dan menyiapkan data ----------
data_path = Path(__file__).resolve().parent / "Mall_Customers.csv"
df = pd.read_csv(data_path)
df["Age Group"] = pd.cut(
    df["Age"],
    bins=[17, 25, 35, 45, 55, 70],
    labels=["18-25", "26-35", "36-45", "46-55", "56-70"]
)

# ---------- Sidebar ----------
datasets = {"Mall Customers": df}
uploaded_files = st.sidebar.file_uploader(
    "Tambahkan dataset CSV",
    type=["csv"],
    accept_multiple_files=True
)

for file_index, uploaded_file in enumerate(uploaded_files, start=1):
    try:
        uploaded_df = pd.read_csv(uploaded_file)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError, ValueError) as error:
        st.sidebar.error(f"Gagal membaca {uploaded_file.name}: {error}")
        continue

    dataset_name = uploaded_file.name
    if dataset_name in datasets:
        dataset_name = f"{dataset_name} ({file_index})"
    datasets[dataset_name] = uploaded_df

selected_dataset = st.sidebar.selectbox("Dataset aktif", list(datasets.keys()))
df = datasets[selected_dataset]

st.sidebar.title("📊 Analisis Dataset")
menu = st.sidebar.selectbox(
    "Pilih Menu",
    ["Beranda", "Dataset", "Statistik", "Visualisasi"]
)

# ---------- Halaman Beranda ----------
if menu == "Beranda":
    st.title(f"📊 {selected_dataset}")
    st.header("Analisis Dataset")
    st.write("Gunakan menu di samping untuk melihat data, statistik, dan visualisasi.")

    st.subheader("Informasi Dataset")
    col1, col2, col3 = st.columns(3)
    col1.metric("Jumlah Data", f"{len(df):,}")
    col2.metric("Jumlah Fitur", len(df.columns))
    col3.metric("Dataset Aktif", selected_dataset)

# ---------- Halaman Dataset ----------
elif menu == "Dataset":
    st.title(f"📊 Dataset: {selected_dataset}")
    st.write("Berikut isi dataset yang sedang dipilih.")
    st.dataframe(df, width="stretch")

# ---------- Halaman Statistik ----------
elif menu == "Statistik":
    st.title(f"📈 Statistik: {selected_dataset}")
    st.write("Statistik deskriptif untuk kolom numerik dan kategorikal.")
    st.dataframe(df.describe(include="all").transpose(), width="stretch")

# ---------- Halaman Visualisasi ----------
elif menu == "Visualisasi":
    st.title(f"📊 Visualisasi: {selected_dataset}")

    if {"Age Group", "Spending Score (1-100)"}.issubset(df.columns):
        st.subheader("Rata-rata Spending Score Berdasarkan Kelompok Usia")
        group_data = df.groupby("Age Group", observed=True)["Spending Score (1-100)"].mean()

        fig, ax = plt.subplots(figsize=(8, 4))
        group_data.plot(kind="bar", ax=ax)
        ax.set_title("Rata-rata Spending Score Berdasarkan Kelompok Usia")
        ax.set_xlabel("Kelompok Usia")
        ax.set_ylabel("Rata-rata Spending Score")
        plt.xticks(rotation=0)
        plt.tight_layout()
        st.pyplot(fig)

    if {"Annual Income (k$)", "Spending Score (1-100)"}.issubset(df.columns):
        st.subheader("Annual Income vs Spending Score")
        fig, ax = plt.subplots(figsize=(8, 4))
        if "Gender" in df.columns:
            for gender, group in df.groupby("Gender"):
                ax.scatter(
                    group["Annual Income (k$)"],
                    group["Spending Score (1-100)"],
                    label=gender,
                    alpha=0.7
                )
            ax.legend()
        else:
            ax.scatter(
                df["Annual Income (k$)"],
                df["Spending Score (1-100)"],
                alpha=0.7
            )
        ax.set_title("Annual Income vs Spending Score")
        ax.set_xlabel("Annual Income (k$)")
        ax.set_ylabel("Spending Score (1-100)")
        plt.tight_layout()
        st.pyplot(fig)

    numeric_columns = df.select_dtypes(include="number").columns.tolist()
    if numeric_columns:
        st.subheader("Distribusi Kolom Numerik")
        histogram_column = st.selectbox("Pilih kolom", numeric_columns)
        fig, ax = plt.subplots(figsize=(8, 4))
        df[histogram_column].dropna().plot(kind="hist", bins=20, ax=ax)
        ax.set_title(f"Distribusi {histogram_column}")
        ax.set_xlabel(histogram_column)
        plt.tight_layout()
        st.pyplot(fig)

        if len(numeric_columns) > 1:
            st.subheader("Hubungan Antar Kolom Numerik")
            x_column = st.selectbox("Sumbu X", numeric_columns, index=0)
            y_column = st.selectbox(
                "Sumbu Y",
                numeric_columns,
                index=1 if numeric_columns[0] == x_column else 0
            )
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.scatter(df[x_column], df[y_column], alpha=0.7)
            ax.set_xlabel(x_column)
            ax.set_ylabel(y_column)
            ax.set_title(f"{x_column} vs {y_column}")
            plt.tight_layout()
            st.pyplot(fig)
    else:
        st.info("Dataset ini tidak memiliki kolom numerik untuk divisualisasikan.")

    if "Age" in df.columns and pd.api.types.is_numeric_dtype(df["Age"]):
        age_values = df["Age"].dropna()
        if not age_values.empty:
            min_age = float(age_values.min())
            max_age = float(age_values.max())
            st.subheader("Filter Berdasarkan Usia")
            if min_age < max_age:
                age_range = st.slider(
                    "Pilih Rentang Usia",
                    min_value=min_age,
                    max_value=max_age,
                    value=(min_age, max_age)
                )
                selected = df[df["Age"].between(age_range[0], age_range[1])]
            else:
                selected = df[df["Age"] == min_age]
            st.write(f"Menampilkan {len(selected)} baris berdasarkan usia.")
            st.dataframe(selected.head(50), width="stretch")