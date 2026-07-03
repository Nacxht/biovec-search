import logging
import os
from contextlib import asynccontextmanager

import kagglehub
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

# Konfigurasi untuk logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

model = None
df = None
doc_embeddings = None


class SearchQuery(BaseModel):
    query: str
    top_k: int = 5


@asynccontextmanager
async def lifespan(app: FastAPI):
    global model, df, doc_embeddings

    # Mengunduh dataset (jika dataset sudah ada, tidak akan didownload lagi)
    logger.info("Mengunduh dataset...")
    path = kagglehub.dataset_download(
        "kanchana1990/biomedical-research-abstracts-20242026"
    )
    logger.info("Dataset berhasil diunduh!")

    # Mencari file CSV di folder hasil unduhan
    csv_file = next((f for f in os.listdir(path) if f.endswith(".csv")), None)
    if not csv_file:
        raise Exception("File CSV tidak ditemukan di dataset!")

    csv_path = os.path.join(path, csv_file)

    # Load dataset
    logger.info("Memuat dataset...")
    df = pd.read_csv(csv_path)
    df = df.head(2000)  # Mengambil 2000 baris pertama untuk efisiensi komputasi
    df = df.fillna(
        ""
    )  # Mengisi missing value dengan string kosong agar tidak error saat digabungkan
    logger.info(f"Dataset berhasil dimuat: {len(df)} rows")

    # Menggabungkan Judul dan Abstrak
    logger.info("Menggabungkan kolom judul dan abstrak untuk indexing...")

    # Memastikan nama kolom sesuai (title dan abstract)
    title_col = "title" if "title" in df.columns else df.columns[1]
    abstract_col = "abstract" if "abstract" in df.columns else df.columns[2]

    # Membuat kolom baru berisi gabungan "Judul. Abstrak"
    # Diubah menjadi string terlebih dahulu (astype(str)) untuk menghindari error tipe data
    df["combined_text"] = (
        df[title_col].astype(str) + ". " + df[abstract_col].astype(str)
    )

    # Mengambil teks yang sudah digabung menjadi list untuk di-encode
    texts_to_index = df["combined_text"].tolist()

    # Memuat model untuk dense retrieval
    logger.info("Memuat model untuk dense retrieval (Sentence Transformers)...")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    logger.info("Model berhasil dimuat!")

    # Proses embedding atau indexing
    logger.info("Mengubah teks gabungan menjadi Vektor (Indexing)...")
    # Menggunakan texts_to_index (Judul + Abstrak) alih-alih hanya Abstrak
    doc_embeddings = model.encode(texts_to_index)
    logger.info("Indexing selesai!")

    logger.info("Server siap menerima request!")
    yield

    # Cleanup ketika server dimatikan
    logger.info("Server dimatikan, membersihkan memori.")
    model = None
    df = None
    doc_embeddings = None
    logger.info("Cleanup selesai!")


# Inisialisasi FastAPI
app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*"
    ],  # Mengizinkan semua origin (malas setup spesifik, karena masih local)
    allow_credentials=True,
    allow_methods=["*"],  # Mengizinkan semua method (GET, POST, dll)
    allow_headers=["*"],  # Mengizinkan semua jenis header
)


# Endpoint untuk pencarian
@app.post("/search")
async def search(request: SearchQuery):
    global model, df, doc_embeddings

    if model is None or df is None:
        raise HTTPException(
            status_code=500,
            detail="Backend sedang inisialisasi, coba lagi setelah beberapa saat.",
        )

    # Ubah query dari user menjadi vektor
    query_vector = model.encode([request.query])[0]

    # Hitung jarak kesamaan menggunakan DOT PRODUCT (Sesuai syarat: Dilarang Cosine Similarity)
    # Semakin besar nilai dot product, semakin mirip maknanya
    scores = np.dot(doc_embeddings, query_vector)  # pyright: ignore[reportArgumentType]

    # Urutkan dari skor tertinggi ke terendah, ambil top_k
    top_indices = np.argsort(scores)[::-1][: request.top_k]

    # Format hasil pencarian (menampilkan similarity score juga)
    results = []
    for idx in top_indices:
        row = df.iloc[int(idx)]

        # Merakit tanggal publikasi yang rapi (Bulan dan Tahun digabung)
        pub_month = str(row.get("pub_month", "")).strip()
        pub_year = str(row.get("pub_year", "")).strip()
        pub_date = (
            f"{pub_month} {pub_year}".strip()
            if pub_year
            else str(row.get("month_year", "-"))
        )

        # Membuat link ke PubMed menggunakan PMID untuk membuka sumber asli jurnal
        pmid = str(row.get("pmid", "")).strip()
        pubmed_url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "#"

        results.append(
            {
                "score": float(scores[idx]),
                "title": str(row.get("title", "No Title")),
                "abstract": str(row.get("abstract", "No Abstract")),
                "journal": str(row.get("journal", "Unknown Journal")),
                "publication_date": pub_date,
                "doi": str(row.get("doi", "")).strip(),
                "url": pubmed_url,  # Tautan langsung ke sumber asli
            }
        )

    return {
        "query": request.query,
        "method": "Dense Retrieval (Dot Product)",
        "results": results,
    }


# Endpoint untuk testing API
@app.get("/")
async def root():
    return {"message": "BioVec Search API berjalan dengan lancar!"}
