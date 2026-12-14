COSMOS ANALYTICS — Explore Any Dataset

1. Extract this ZIP folder.
2. Open the folder in Visual Studio Code.
3. Open Terminal in this folder.
4. Install dependencies using Python 3.10:
   py -3.10 -m pip install -r requirements.txt
5. Run:
   py -3.10 -m streamlit run app.py
6. Upload any clean CSV, XLSX or XLS file using the left sidebar.

Pages:
- Overview: dynamic KPI cards and dataset composition
- Data Profile: data types, missing values, unique values and descriptive statistics
- Visual Studio: interactive chart builder
- Data Explorer: search, category filtering and CSV export
- Geographic Map: map valid latitude/longitude columns

The app is generic and does not require meteorite-specific column names.
For geographic mapping, choose the correct latitude and longitude columns.
This dashboard explores and visualizes data; it does not automatically clean every dataset.
