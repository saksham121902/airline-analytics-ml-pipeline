"""
Optimized ML pipeline for customer booking data:
- Faster model training
- Faster SHAP computation (uses sampling + fewer trees)
- Same output files as before
"""

import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
import shap
import matplotlib.pyplot as plt
import seaborn as sns
from pptx import Presentation
from pptx.util import Inches
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, 'customer_booking.csv')
OUTPUT_DIR = BASE_DIR

print('Loading data...')
try:
    df = pd.read_csv(CSV_PATH, encoding='utf-8')
except:
    df = pd.read_csv(CSV_PATH, encoding='latin1')
print('Rows, cols:', df.shape)

# Lower column names
df.columns = [c.strip().lower() for c in df.columns]

if 'booking_complete' not in df.columns:
    raise SystemExit("Target column 'booking_complete' not found.")

# Ensure numerics
numeric_cols = ['num_passengers', 'purchase_lead', 'length_of_stay',
                'flight_hour', 'flight_duration']
for c in numeric_cols:
    if c in df.columns:
        df[c] = pd.to_numeric(df[c], errors='coerce')

# Simple feature engineering
if 'route' in df.columns:
    df['origin_code'] = df['route'].str[:3]
    df['dest_code'] = df['route'].str[3:]

extras = ['wants_extra_baggage', 'wants_preferred_seat', 'wants_in_flight_meals']
for e in extras:
    if e in df.columns:
        df[e] = pd.to_numeric(df[e], errors='coerce').fillna(0).astype(int)

if 'flight_day' in df.columns:
    df['flight_day'] = df['flight_day'].astype(str)

if 'booking_origin' in df.columns:
    df['booking_origin'] = df['booking_origin'].fillna('(not set)')

# Select features
features = [c for c in df.columns if c not in ['booking_complete', 'route']]
X = df[features]
y = df['booking_complete'].astype(int)

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

# Preprocessing
cat_features = [c for c in X.columns if X[c].dtype == 'object']
num_features = [c for c in X.columns if c not in cat_features]

numeric_transformer = Pipeline([('imputer', SimpleImputer(strategy='median'))])

cat_transformer = Pipeline([
    ('imputer', SimpleImputer(strategy='constant', fill_value='missing')),
    ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
])

preprocessor = ColumnTransformer(
    transformers=[
        ('num', numeric_transformer, num_features),
        ('cat', cat_transformer, cat_features)
    ])

# ✅ Faster Random Forest
clf = Pipeline(steps=[
    ('pre', preprocessor),
    ('rf', RandomForestClassifier(
        n_estimators=30,      # much faster
        max_depth=10,         # added for speed
        n_jobs=-1,
        random_state=42,
        verbose=1))
])

print("Fitting model (optimized)...")
clf.fit(X_train, y_train)

joblib.dump(clf, os.path.join(OUTPUT_DIR, 'model.joblib'))

# Predictions & metrics
y_pred_proba = clf.predict_proba(X_test)[:, 1]
y_pred = clf.predict(X_test)

metrics = {
    'roc_auc': roc_auc_score(y_test, y_pred_proba),
    'precision': precision_score(y_test, y_pred),
    'recall': recall_score(y_test, y_pred),
    'f1': f1_score(y_test, y_pred),
    'confusion_matrix': confusion_matrix(y_test, y_pred).tolist()
}

with open(os.path.join(OUTPUT_DIR, 'metrics.txt'), 'w') as f:
    for k, v in metrics.items():
        f.write(f'{k}: {v}\n')

# Save predictions
pred_df = X_test.copy()
pred_df['y_true'] = y_test
pred_df['y_pred'] = y_pred
pred_df['y_proba'] = y_pred_proba
pred_df.to_csv(os.path.join(OUTPUT_DIR, 'predictions.csv'), index=False)

# ✅ Faster SHAP computation
print("Computing SHAP (sampled, faster)...")
X_sample = X_test.sample(n=min(150, len(X_test)), random_state=42)  # much smaller sample
pre = clf.named_steps['pre']
rf = clf.named_steps['rf']
X_trans = pre.transform(X_sample)

# Feature names after one-hot
cat_names = list(pre.named_transformers_['cat'].named_steps['onehot'].get_feature_names_out(cat_features))
feature_names = num_features + cat_names
shap_matrix = None
try:
    explainer = shap.TreeExplainer(rf)
    sv = explainer.shap_values(X_trans, check_additivity=False)
    # shap may return list (per class) or array; handle both
    if isinstance(sv, list):
        shap_matrix = sv[1] if len(sv) > 1 else sv[0]
    else:
        shap_matrix = sv
except Exception:
    try:
        explainer = shap.Explainer(rf)
        sv = explainer(X_trans)
        shap_matrix = getattr(sv, 'values', sv)
    except Exception:
        shap_matrix = None

if shap_matrix is not None and hasattr(shap_matrix, 'shape'):
    # Fix shape for binary classification - take positive class
    if len(shap_matrix.shape) == 3:
        shap_matrix = shap_matrix[:, :, 1]  # positive class
    elif len(shap_matrix.shape) == 2 and shap_matrix.shape[1] != len(feature_names):
        # Might be (samples, 2 classes) - take second column
        if shap_matrix.shape[1] == 2:
            shap_matrix = shap_matrix[:, 1].reshape(-1, 1)
    
    # SHAP summary plot (legacy)
    try:
        plt.figure(figsize=(8,6))
        shap.summary_plot(shap_matrix, features=X_trans, feature_names=feature_names, show=False)
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR,'shap_summary.png'))
        plt.close()
    except Exception:
        # If plotting fails, skip summary plot
        pass

    # Global feature importance via mean absolute SHAP
    shap_abs_mean = np.mean(np.abs(shap_matrix), axis=0)
    imp_df = pd.DataFrame({'feature':feature_names,'shap_mean_abs':shap_abs_mean})
    imp_df = imp_df.sort_values('shap_mean_abs', ascending=False)
    imp_df.to_csv(os.path.join(OUTPUT_DIR,'feature_importance.csv'), index=False)
else:
    # Fallback: use RandomForest feature_importances_ on transformed space
    try:
        importances = rf.feature_importances_
        imp_df = pd.DataFrame({'feature':feature_names,'rf_importance':importances}).sort_values('rf_importance', ascending=False)
        imp_df.head(20).to_csv(os.path.join(OUTPUT_DIR,'feature_importance.csv'), index=False)
        plt.figure(figsize=(8,6))
        sns.barplot(data=imp_df.head(20), x='rf_importance', y='feature')
        plt.title('Top 20 features by RF importance (fallback)')
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR,'feature_importance.png'))
        plt.close()
    except Exception:
        pass

# Top 20 importance plot
plt.figure(figsize=(8, 6))
sns.barplot(data=imp_df.head(20), x='shap_mean_abs', y='feature')
plt.title('Top 20 Features by SHAP Importance')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, 'feature_importance.png'))
plt.close()

# ✅ One-slide PPT summary
prs = Presentation()
slide = prs.slides.add_slide(prs.slide_layouts[5])
slide.shapes.title.text = "Model Summary – Booking Prediction"

text = slide.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(9), Inches(1.5)).text_frame
text.text = (
    f"ROC AUC: {metrics['roc_auc']:.3f} | "
    f"Precision: {metrics['precision']:.3f} | "
    f"Recall: {metrics['recall']:.3f} | "
    f"F1: {metrics['f1']:.3f}"
)

img_path = os.path.join(OUTPUT_DIR, 'feature_importance.png')
if os.path.exists(img_path):
    slide.shapes.add_picture(img_path, Inches(0.5), Inches(2.5), width=Inches(9))

prs.save(os.path.join(OUTPUT_DIR, 'model_summary.pptx'))

print("✅ Done! Faster pipeline complete.")
