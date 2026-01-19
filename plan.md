# U.S. Financial Markets Analytics Dashboard

## Phase 1: Treasury Markets / Yield Curve Analytics Page ✅
- [x] Create app structure with navigation (Treasuries, Equities, PCA-Clustering) and header with timestamp
- [x] Build yield curve data fetching from yfinance (3M, 5Y, 10Y, 30Y Treasury yields)
- [x] Implement 3D yield curve surface evolution chart using Plotly
- [x] Create 2D yield curve heatmap visualization (maturity vs date, color-coded rates)
- [x] Build monthly yield curve "replay" player with time scrubber and play/pause controls
- [x] Add term-spread indicator area chart (10Y-3M spread with shaded negative regions)

---

## Phase 2: S&P 500 PCA & Clustering Analysis Page ✅
- [x] Fetch S&P 500 constituent data and 2-year daily returns
- [x] Implement PCA dimensionality reduction with explained variance bar chart
- [x] Create correlation heatmaps (before/after clustering comparison)
- [x] Build 3D PCA scatter plot with K-Means cluster assignments (11 clusters)
- [x] Add cluster attribution breakdown by GICS sector with stacked visualization

---

## Phase 3: Equity Performance & Market Breadth Dashboard ✅
- [x] Create sector/industry treemap for YTD attribution (size=weight, color=performance)
- [x] Build grouped bar chart for sector equal-weight returns (YTD vs 1Y vs 2022)
- [x] Implement multi-line cumulative growth chart for sector performance
- [x] Create bubble scatter plot (1M vs YTD returns, size=market cap, color=sector)
- [x] Add industry-level 1-month returns horizontal bar chart