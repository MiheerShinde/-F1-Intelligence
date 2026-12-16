
# 🏎️ F1 Intelligence

### Formula 1 Racing Analytics Dashboard

F1 Intelligence is an interactive motorsport analytics
platform built using Python, Streamlit and OpenF1.

The platform transforms historical Formula 1 race data
into interactive visualizations, statistical comparisons
and automated performance insights.

## Features

- Historical Formula 1 race data integration
- Dynamic season and Grand Prix selection
- Race results and driver information
- Driver performance comparison
- Lap time and lap delta analysis
- Historical speed, throttle, brake, RPM and gear charts
- Interactive circuit speed heatmaps
- Team-colored driver profile cards
- Statistical performance scoring
- Automated rule-based insights
- Sector performance comparison
- Professional dark-themed dashboard

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Core programming |
| Streamlit | Web application |
| Pandas | Data processing |
| NumPy | Numerical operations |
| Plotly | Interactive visualization |
| OpenF1 API | Historical race data |
| Requests | REST API integration |
| HTML and CSS | User interface |

## System Architecture

OpenF1 REST API
        |
Data Collection
        |
Data Cleaning and Preprocessing
        |
Statistical Analysis
        |
Visualization and Insights Engine
        |
Streamlit Dashboard

## Installation

Clone the repository:

    git clone <your-repository-url>

Navigate to the project:

    cd F1-Intelligence

Create a virtual environment:

    python -m venv venv

Activate the environment on macOS/Linux:

    source venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

Run the application:

    python -m streamlit run app.py

## AI and Data Science Concepts

- Exploratory Data Analysis
- Data Preprocessing
- Feature Extraction
- Descriptive Statistics
- Time-Series Analysis
- Timestamp Synchronization
- Data Normalization
- Weighted Performance Scoring
- Rule-Based Intelligence
- Natural Language Generation

## Limitations

The application uses historical data.
Data availability depends on the OpenF1 API.
Performance scores are custom statistical indicators,
not official Formula 1 driver ratings.

The insights engine uses predefined statistical rules,
not a trained machine learning model.

## Future Enhancements

- Machine learning-based lap time prediction
- Tyre degradation modeling
- Historical pit stop analysis
- Weather impact analysis
- Season-wide performance trends

## Developer

Miheer Sunil Shinde

Artificial Intelligence and Data Science

## Data Source

https://openf1.org/

## Disclaimer

This is an independent educational project.
It is not affiliated with Formula 1 or its teams.



## Dashboard Screenshots

### Dashboard Overview
![Dashboard](screenshots/dashboard.png)

### Driver Comparison
![Comparison](screenshots/comparison.png)

### Telemetry Analysis
![Telemetry](screenshots/telemetry.png)

### Circuit Heatmap
![Heatmap](screenshots/heatmap.png)

## V2.0 – Machine Learning Edition

F1 Intelligence now integrates machine learning and explainable AI with historical Formula 1 racing analytics.

### Machine Learning Features

- Historical lap time prediction
- Linear Regression and Random Forest Regression
- Previous-lap baseline model
- MAE, RMSE and R² evaluation metrics
- Explainable AI using feature importance
- Actual vs predicted lap time visualization
- Driver-specific prediction analysis
- Residual error distribution
- Automated model evaluation
- Downloadable prediction datasets

### ML Dashboard

![ML Dashboard](screenshots/ml_dashboard.png)

### Model Comparison

![Model Comparison](screenshots/model_comparison.png)

### Explainable AI

![Feature Importance](screenshots/feature_importance.png)

### Prediction Analysis

![Predictions](screenshots/predictions.png)

### Residual Error Analysis

![Residual Analysis](screenshots/residual_analysis.png)

### Technical Improvements

- Robust ISO8601 timestamp parsing
- Improved handling of missing telemetry data
- Consistent UTC timestamp processing
- Improved circuit heatmap data processing

### Limitations

Models are evaluated on held-out historical lap records. Results do not guarantee accurate predictions for future or unseen races.

### Live Application

https://f1intelligence.streamlit.app/

### Disclaimer

This is an independent educational and portfolio project. It is not affiliated with Formula 1 or the FIA.