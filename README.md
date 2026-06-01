# 📊 Enterprise Sales & Revenue Intelligence Dashboard

A production-grade, interactive Business Intelligence (BI) dashboard built with Python, Streamlit, and Plotly. This application provides real-time data ingestion from multiple financial sources (CSV, Excel, and SQL Databases) to monitor core executive KPIs, track chronological revenue trends, and isolate product performance metrics.

---

## 🚀 Key Features

* **Multi-Source Data Ingestion:** Seamlessly import transactional data from flat files (`.csv`, `.xlsx`) or pull live records dynamically via an integrated SQLite database wrapper.
* **Executive KPI Tracking:** Automated calculation and display of mission-critical corporate metrics:
  * Total Revenue ($)
  * Gross Volume Units Sold
  * Average Order Value (AOV)
  * Unique Active Inventory SKUs
* **Interactive Slicers & Filters:** Global sidebar controller featuring a dual-handle chronological date slider and multi-select product/regional filter masks.
* **Advanced Data Visualization:** Powered by Plotly Express, featuring responsive, fluid graphical components:
  * Temporal Revenue Area Timeline
  * Horizontally Ranked Top-Product Distribution Scale
  * Geographic/Regional Market Contribution Donut Chart
* **Administrative Audit Export:** Natively compile filtered multi-dimensional subsets into locally downloadable clean CSV reports at the click of a button.

---

## 🛠️ Tech Stack & Architecture

* **Framework:** Streamlit (Application Interface & State Management)
* **Data Processing:** Pandas (DataFrame manipulations, masks, and calculations)
* **Visualization Engine:** Plotly Express (Interactive Vector Graphics)
* **Storage Layer:** SQLite3 (Relational Embedded Database management)
* **Styling Layer:** Embedded Custom CSS UI Containers

---

## 📦 Installation & Setup

### 1. Clone the Repository
```bash
git clone [https://github.com/Sharick-Codes/Sales & Revenue Analysis Dashboard.git](https://github.com/Sharick-Codes/Sales & Revenue Analysis Dashboard.git)
cd Sales & Revenue Analysis Dashboard