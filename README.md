# Nuclear Outages Data Pipeline & API

This project implements a complete data pipeline and API service for nuclear outage data. It includes data extraction, transformation, storage, an API layer, and testing.

---

##  Project Overview

The system consists of:

* **Connector Script**: Extracts and processes data from the EIA API
* **Data Model**: Cleans and structures the dataset
* **API Service (FastAPI)**: Serves processed data
* **Frontend (HTML Dashboard)**: Allows filtering and visualization
* **Tests**: Validate API and data integrity

---

## ⚙️ Requirements

* Python 3.10+ (recommended)
* pip

---

## 🚀 Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/lesliegeronimo/EIA-pipeline.git
cd eia_pipeline
```

---

### 2. Create virtual environment

```bash
python3 -m venv venv
```

---

### 3. Activate environment

**Mac/Linux:**

```bash
source venv/bin/activate
```

**Windows:**

```bash
venv\Scripts\activate
```

---

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Running the Project

### 1. Start the API

```bash
uvicorn api:app
```

API will be available at:

```
http://127.0.0.1:8000
```

---

### 2. Open the Frontend

Run a simple server:

```bash
python -m http.server 5500
```

Then open:

```
http://localhost:5500
```

---

## 🔄 Data Pipeline

To verify the API is running:

```
GET http://127.0.0.1:8000/
```

### Response Format

```json
{
  "message": "Nuclear Outages API running"
}
```
--- 

To refresh and reload data:

```
GET /refresh
```

This endpoint:

* Runs the connector script
* Updates the dataset
* Reloads the API data

### Response Format

```json
{
  "message": "Data successfully refreshed" 
}
```

---


## 📘 Interactive API Documentation

This API is built with FastAPI, which automatically generates interactive documentation.

You can access it at:

```
http://127.0.0.1:8000/docs
```

### Features

* Explore all available endpoints
* Test API requests directly from the browser
* View all query parameters and filters
* Inspect request and response formats

### Available Filters in `/data`

The `/data` endpoint supports advanced filtering and pagination:

* `limit`, `offset` → pagination
* `start_date`, `end_date` → date range filtering
* `min_outage`, `max_outage` → outage filtering
* `min_percent_outage`, `max_percent_outage` → percentage filtering
* `min_capacity`, `max_capacity` → capacity filtering
* `sort_by`, `order` → sorting results

These can be tested interactively using the `/docs` interface.

---

## 📊 API Endpoints

### 1. Get Data

```
GET /data
```

#### Query Parameters:

| Parameter  | Description                |
| ---------- | -------------------------- |
| start_date | Filter from date (YYYY-MM) |
| end_date   | Filter to date (YYYY-MM)   |
| sort_by    | capacity, outage, period   |
| order      | asc / desc                 |
| limit      | number of records          |
| offset     | pagination offset          |

#### Example:

```
/data?start_date=2020-01&end_date=2022-01&sort_by=capacity&order=desc
```

---

### Response Format

```json
{
  "total": 1000,
  "count": 100,
  "data": [
    {
      "period": "2020-01-01",
      "capacity": 100000,
      "outage": 5000,
      "percent_outage": 5.0
    }
  ]
}
```

---

--- 

## 🧪 Running Tests

### Install test dependencies (if not already installed)

```bash
pip install pytest
```

---

### Run all tests

```bash
pytest -v
```

---

### Run specific tests

```bash
pytest test/test_api_pipeline.py -v
pytest test/test_data_model.py -v
```

---

## 🧱 Project Structure

```
eia_pipeline/
│
├── api.py                  # FastAPI app
├── main.py                 # Connector script
├── data/                  # Parquet dataset
├── test/
│   ├── test_api_pipeline.py
│   └── test_data_model.py
├── index.html             # Frontend dashboard
├── requirements.txt
└── README.md
```

---

## 🔐 Features Implemented

* ✔ Data extraction from API
* ✔ Incremental data loading (avoid duplicates)
* ✔ Data transformation and cleaning
* ✔ REST API with filtering, sorting, pagination
* ✔ Frontend dashboard
* ✔ Unit and integration tests

---

## ⚠️ Notes

* Ensure your API key is configured if required
* Avoid using `--reload` in production
* Use virtual environments to prevent dependency issues

---

## ✨ Future Improvements

* Authentication & authorization
* Deployment to cloud (AWS/GCP/Azure)
* Caching for performance
* Advanced analytics

---

## 👩‍💻 Author

Leslie Gerónimo Soto

---

### References

1. **Sara Juárez Matías**  
   - Relationship: Service Social Supervisor at Comisión Nacional del Agua  
   - Can speak about my work ethic, analytical skills, and responsibility in professional environments.  
   - Contact:  [sara.juarez@conagua.gob.mx]

2. **Santiago Iván Reyes Medina**  
   - Relationship: Academic project teammate (Computer Science, UNAM)  
   - Can speak about my programming skills, teamwork, and problem-solving abilities.  
   - Contact: [santiagorm.oficial@gmail.com]