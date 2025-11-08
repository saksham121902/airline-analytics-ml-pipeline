# Airline Analytics Projects

This repository contains two data science projects for airline operations and customer analytics.

---

## 📌 Project 1: Customer Booking Prediction - ML Pipeline

A machine learning project that predicts customer booking completion using RandomForest classification and SHAP interpretability analysis.

### 📊 Dataset
**File:** `customer_booking.csv`  
**Size:** 50,000 rows × 14 columns  
**Target:** `booking_complete` (0=incomplete, 1=complete)  
**Class Distribution:** 15% complete, 85% incomplete

### 🚀 Quick Start

```bash
# Install dependencies
pip install pandas scikit-learn shap matplotlib seaborn python-pptx joblib

# Run the ML pipeline
python ml_pipeline.py
```

**Runtime:** ~5-10 seconds

### 📁 Generated Outputs

| File | Description |
|------|-------------|
| `model.joblib` | Trained RandomForest model |
| `predictions.csv` | Test predictions with probabilities |
| `metrics.txt` | ROC AUC, precision, recall, F1 |
| `feature_importance.png` | Top 20 features bar chart |
| `shap_summary.png` | SHAP interpretation plot |
| **`model_summary.pptx`** | **Executive summary slide** |

### 📈 Model Performance
- **ROC AUC:** 0.77 (good discriminative power)
- **Algorithm:** RandomForest (30 trees, max_depth=10)
- **Interpretability:** SHAP values for feature importance

### 🔍 Key Insights

**Top Features Driving Bookings:**
1. **Booking Origin (Australia)** - 0.024 importance
2. **Booking Origin (Malaysia)** - 0.021 importance  
3. **Flight Duration** - 0.010 importance
4. **Length of Stay** - 0.009 importance
5. **Wants Preferred Seat** - 0.006 importance

**Business Takeaways:**
- Geographic location is the strongest predictor
- Longer flights correlate with completion patterns
- Customer preferences signal booking intent

---

## 📌 Project 2: Lounge Eligibility & Capacity Model

A capacity planning tool for British Airways Terminal 3 lounge operations that estimates eligible passenger counts by tier.

### 📊 Components
- `lookup_table.csv`: Reusable lookup (route categories → T1/T2/T3 eligibility %)
- `template_schedule.csv`: Flight schedule template
- `lounge_model.py`: Python script for demand estimation
- `lounge_demand.xlsx`: Excel workbook with analysis

### 🚀 Quick Start

```bash
# Run the lounge model
python lounge_model.py
```

### 📁 Generated Outputs
- `sample_output.csv`: Per-flight eligible passenger counts
- `peak_windows.csv`: 2-hour sliding window peak demand analysis
- `lounge_demand.xlsx`: Excel workbook with 4 sheets

### 🔍 Key Features
- **Time-of-day modifiers:**
  - Early (<07:00): T1/T2 ×1.10, T3 ×1.05
  - Evening (≥18:00): T1/T2 ×1.05, T3 ×1.02
- **Peak window analysis:** Sliding 2-hour windows with 30-min steps
- **Route categories:** 6 categories (SH-EU, SH-LEIS, LH-NA, LH-APAC, LH-MEAF, LH-PREMIUM)

---

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- pip package manager

### Install All Dependencies

```bash
pip install pandas scikit-learn shap matplotlib seaborn python-pptx joblib openpyxl
```

---

## 📂 Project Structure

```
.
├── ml_pipeline.py              # Customer booking ML pipeline
├── customer_booking.csv        # Booking dataset (50k rows)
├── model.joblib               # Trained ML model
├── predictions.csv            # Model predictions
├── metrics.txt                # Performance metrics
├── feature_importance.png     # Feature importance chart
├── shap_summary.png          # SHAP visualization
├── model_summary.pptx        # Executive summary slide
│
├── lounge_model.py           # Lounge capacity model
├── lookup_table.csv          # Eligibility lookup table
├── template_schedule.csv     # Flight schedule template
├── lounge_demand.xlsx        # Excel analysis workbook
├── peak_windows.csv          # Peak demand windows
│
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

---

## 🔄 Future Improvements

### ML Pipeline
- Threshold optimization for imbalanced classes
- SMOTE for class balancing
- Hyperparameter tuning (grid search)
- Cross-validation for robust estimates

### Lounge Model
- Real-time API integration
- Sensitivity analysis (low/medium/high scenarios)
- Multi-day forecasting
- Tier conversion rules (T1→T2 when full)

---

## 📝 License

Educational project for data science demonstration.

## 👤 Author

Airline analytics and machine learning projects.

## 🙏 Acknowledgments

- scikit-learn for ML infrastructure
- SHAP for model interpretability
- pandas for data manipulation
