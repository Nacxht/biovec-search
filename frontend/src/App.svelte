<script lang="ts">
  interface SearchResult {
    score: number;
    title: string;
    abstract: string;
    journal: string;
    publication_date: string;
    doi: string;
    url: string;
  }

  interface SearchResponse {
    query: string;
    method: string;
    results: SearchResult[];
  }

  let query: string = "";
  let results: SearchResult[] = [];
  let method: string = "";
  let isLoading: boolean = false;
  let errorMessage: string = "";
  let hasSearched: boolean = false;

  function highlightText(text: string, query: string): string {
    if (!query.trim()) return text;

    const words = query
      .toLowerCase()
      .split(/\s+/)
      .filter((word) => word.length > 2);
    if (words.length === 0) return text;

    const regex = new RegExp(`(${words.join("|")})`, "gi");
    return text.replace(regex, '<mark class="highlight">$1</mark>');
  }

  async function handleSearch(): Promise<void> {
    if (!query.trim()) return;

    hasSearched = true;
    isLoading = true;
    errorMessage = "";
    results = [];

    try {
      const response = await fetch("http://localhost:8000/search", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          query: query,
          top_k: 5,
        }),
      });

      if (!response.ok) {
        throw new Error("Gagal mengambil data dari server.");
      }

      // Type casting pada hasil response JSON
      const data: SearchResponse = await response.json();
      results = data.results;
      method = data.method;
    } catch (error: any) {
      errorMessage = error.message || "Terjadi kesalahan koneksi ke backend.";
    } finally {
      isLoading = false;
    }
  }
</script>

<main class="app-container" class:centered={!hasSearched && !isLoading}>
  <header class="medical-header" class:centered={!hasSearched && !isLoading}>
    <div class="logo-area">
      <i class="fa-solid fa-dna icon"></i>
      <h1>BioVec <span class="highlight">Search</span></h1>
    </div>
    <p class="subtitle">Biomedical Research Semantic Search Engine</p>
  </header>

  <section class="search-section" class:centered={!hasSearched && !isLoading}>
    <form on:submit|preventDefault={handleSearch} class="search-box">
      <input
        type="text"
        bind:value={query}
        placeholder="Masukkan kata kunci medis (misal: 'cancer treatment', 'diabetes risk', 'cardiovascular')..."
        disabled={isLoading}
      />
      <button type="submit" disabled={isLoading || !query.trim()}>
        {#if isLoading}
          <span class="spinner"></span> Mencari...
        {:else}
          Cari Artikel
        {/if}
      </button>
    </form>
  </section>

  <section class="content-section" class:visible={hasSearched || isLoading}>
    {#if errorMessage}
      <div class="alert alert-error">
        Error: {errorMessage} (Pastikan backend FastAPI sudah menyala)
      </div>
    {/if}

    {#if method && results.length > 0}
      <div class="meta-info">
        Metode Retrieval: <span class="badge">{method}</span>
      </div>
    {/if}

    {#if results.length === 0 && !isLoading && method}
      <div class="alert alert-info">
        Tidak ada hasil yang cocok dengan query tersebut.
      </div>
    {/if}

    <div class="results-list">
      {#each results as res}
        <article class="result-card">
          <div class="card-header">
            <div class="similarity-score" title="Dot Product Similarity Score">
              <span class="score-label">Similarity Score</span>
              <span class="score-value">{res.score.toFixed(4)}</span>
            </div>
            <h2 class="result-title">
              {@html highlightText(res.title, query)}
            </h2>
          </div>

          <div class="metadata-row">
            <span class="metadata-badge journal-badge"
              >Journal: {res.journal}</span
            >
            <span class="metadata-badge date-badge"
              >Date Publication: {res.publication_date}</span
            >
            {#if res.doi && res.doi !== "nan"}
              <span class="metadata-badge doi-badge">DOI: {res.doi}</span>
            {/if}
          </div>

          <div class="abstract-box">
            <h3>Abstract:</h3>
            <p>{@html highlightText(res.abstract, query)}</p>
          </div>

          {#if res.url !== "#"}
            <div class="card-actions">
              <a
                href={res.url}
                target="_blank"
                rel="noopener noreferrer"
                class="read-more-btn"
              >
                Baca di PubMed ↗
              </a>
            </div>
          {/if}
        </article>
      {/each}
    </div>
  </section>
</main>

<style>
  /* Base & Theme Variables (Dark Modern Theme) */
  :global(body) {
    margin: 0;
    font-family:
      "Inter",
      -apple-system,
      BlinkMacSystemFont,
      "Segoe UI",
      Roboto,
      sans-serif;
    background: linear-gradient(-45deg, #0f0f1a, #1a1a2e, #16213e, #0d1b2a);
    background-size: 400% 400%;
    animation: gradientBG 15s ease infinite;
    color: #e2e8f0;
    min-height: 100vh;
  }

  @keyframes gradientBG {
    0% {
      background-position: 0% 50%;
    }
    50% {
      background-position: 100% 50%;
    }
    100% {
      background-position: 0% 50%;
    }
  }

  .app-container {
    max-width: 900px;
    margin: 0 auto;
    padding: 20px;
    min-height: 96dvh;
    display: flex;
    flex-direction: column;
  }

  .app-container.centered {
    justify-content: center;
    align-items: center;
  }

  /* Header Styling */
  .medical-header {
    text-align: center;
    margin-bottom: 40px;
    padding-top: 20px;
  }

  .medical-header.centered {
    margin-bottom: 60px;
  }

  .logo-area {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
  }

  .logo-area h1 {
    margin: 0;
    font-size: 3rem;
    line-height: 1.3;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-weight: 800;
    padding-bottom: 10px;
  }

  .logo-area .highlight {
    background: linear-gradient(135deg, #00d9ff 0%, #00ff88 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }

  .icon {
    font-size: 3rem;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    filter: drop-shadow(0 0 20px rgba(102, 126, 234, 0.5));
  }

  .subtitle {
    margin: 10px 0 0 0;
    color: #94a3b8;
    font-size: 1.2rem;
    font-weight: 400;
  }

  /* Search Box Styling */
  .search-section {
    margin-bottom: 30px;
    width: 100%;
  }

  .search-section.centered {
    max-width: 700px;
  }

  .search-box {
    display: flex;
    gap: 12px;
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(20px);
    padding: 8px;
    border-radius: 16px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    border: 1px solid rgba(255, 255, 255, 0.1);
    transition: all 0.3s ease;
  }

  .search-box:focus-within {
    box-shadow: 0 12px 48px rgba(102, 126, 234, 0.3);
    border-color: rgba(102, 126, 234, 0.5);
  }

  .search-box input {
    flex: 1;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    padding: 16px 24px;
    font-size: 1.1rem;
    border-radius: 12px;
    outline: none;
    transition: all 0.3s ease;
    color: #e2e8f0;
  }

  .search-box input::placeholder {
    color: #64748b;
  }

  .search-box input:focus {
    background: rgba(255, 255, 255, 0.08);
    border-color: #667eea;
    box-shadow: 0 0 20px rgba(102, 126, 234, 0.2);
  }

  .search-box button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    padding: 0 36px;
    font-size: 1rem;
    font-weight: 600;
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.3s ease;
    display: flex;
    align-items: center;
    gap: 8px;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
  }

  .search-box button:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6);
  }

  .search-box button:active:not(:disabled) {
    transform: translateY(0);
  }

  .search-box button:disabled {
    background: linear-gradient(135deg, #475569 0%, #334155 100%);
    cursor: not-allowed;
    box-shadow: none;
  }

  /* Content Section */
  .content-section {
    flex: 1;
    opacity: 0;
    transform: translateY(20px);
    transition: all 0.5s ease;
    display: none;
  }

  .content-section.visible {
    opacity: 1;
    transform: translateY(0);
    display: block;
  }

  /* Results List & Cards */
  .meta-info {
    margin-bottom: 20px;
    font-size: 0.95rem;
    color: #94a3b8;
    padding: 12px 16px;
    background: rgba(102, 126, 234, 0.1);
    border-radius: 8px;
    border-left: 4px solid #667eea;
  }

  .badge {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 6px 12px;
    border-radius: 20px;
    font-weight: 600;
    font-size: 0.85rem;
  }

  .results-list {
    display: flex;
    flex-direction: column;
    gap: 24px;
  }

  .result-card {
    background: rgba(255, 255, 255, 0.03);
    backdrop-filter: blur(20px);
    border-radius: 16px;
    padding: 28px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-left: 4px solid #667eea;
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 20px;
    margin-bottom: 16px;
  }

  .result-title {
    margin: 0;
    font-size: 1.4rem;
    background: linear-gradient(135deg, #e2e8f0 0%, #94a3b8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.4;
    flex: 1;
    font-weight: 700;
  }

  /* Score Component */
  .similarity-score {
    background: rgba(0, 255, 136, 0.1);
    border: 1px solid rgba(0, 255, 136, 0.3);
    padding: 10px 16px;
    border-radius: 12px;
    text-align: center;
    min-width: 110px;
    backdrop-filter: blur(10px);
  }

  .score-label {
    display: block;
    font-size: 0.7rem;
    color: #00ff88;
    text-transform: uppercase;
    font-weight: 700;
    letter-spacing: 0.5px;
  }

  .score-value {
    display: block;
    font-size: 1.3rem;
    font-weight: 800;
    color: #00ff88;
    margin-top: 4px;
    text-shadow: 0 0 10px rgba(0, 255, 136, 0.5);
  }

  .abstract-box h3 {
    margin: 0 0 8px 0;
    font-size: 0.9rem;
    color: #667eea;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    font-weight: 700;
  }

  .abstract-box p {
    margin: 0;
    font-size: 0.95rem;
    line-height: 1.7;
    color: #cbd5e1;
    text-align: justify;
  }

  :global(.highlight) {
    background: linear-gradient(
      135deg,
      rgba(102, 126, 234, 0.3) 0%,
      rgba(118, 75, 162, 0.3) 100%
    );
    color: #00ff88;
    padding: 2px 6px;
    border-radius: 4px;
    font-weight: 600;
    text-shadow: 0 0 10px rgba(0, 255, 136, 0.3);
  }

  /* Alerts & Loading Animation */
  .alert {
    padding: 16px 20px;
    border-radius: 12px;
    margin-bottom: 24px;
    font-weight: 500;
    backdrop-filter: blur(10px);
  }

  .alert-error {
    background: rgba(239, 68, 68, 0.1);
    color: #fca5a5;
    border: 1px solid rgba(239, 68, 68, 0.3);
  }

  .alert-info {
    background: rgba(59, 130, 246, 0.1);
    color: #93c5fd;
    border: 1px solid rgba(59, 130, 246, 0.3);
  }

  .spinner {
    width: 18px;
    height: 18px;
    border: 2px solid rgba(255, 255, 255, 0.3);
    border-bottom-color: white;
    border-radius: 50%;
    display: inline-block;
    animation: rotation 1s linear infinite;
  }

  /* Metadata Badges */
  .metadata-row {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 16px;
  }

  .metadata-badge {
    font-size: 0.8rem;
    padding: 6px 14px;
    border-radius: 20px;
    font-weight: 500;
    backdrop-filter: blur(10px);
  }

  .journal-badge {
    background: rgba(99, 102, 241, 0.15);
    color: #a5b4fc;
    border: 1px solid rgba(99, 102, 241, 0.3);
  }
  .date-badge {
    background: rgba(148, 163, 184, 0.15);
    color: #cbd5e1;
    border: 1px solid rgba(148, 163, 184, 0.3);
  }
  .doi-badge {
    background: rgba(236, 72, 153, 0.15);
    color: #f9a8d4;
    border: 1px solid rgba(236, 72, 153, 0.3);
  }

  /* Tombol Action */
  .card-actions {
    margin-top: 20px;
    padding-top: 20px;
    border-top: 1px solid rgba(255, 255, 255, 0.1);
    text-align: right;
  }

  .read-more-btn {
    display: inline-block;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    text-decoration: none;
    font-size: 0.9rem;
    font-weight: 600;
    padding: 10px 20px;
    border-radius: 10px;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
  }

  .read-more-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(102, 126, 234, 0.5);
  }

  @keyframes rotation {
    0% {
      transform: rotate(0deg);
    }
    100% {
      transform: rotate(360deg);
    }
  }

  /* Responsive */
  @media (max-width: 768px) {
    .logo-area h1 {
      font-size: 2rem;
    }

    .icon {
      font-size: 2rem;
    }

    .search-box {
      flex-direction: column;
    }

    .search-box button {
      width: 100%;
      justify-content: center;
    }

    .card-header {
      flex-direction: column;
    }

    .similarity-score {
      width: 100%;
    }
  }
</style>
