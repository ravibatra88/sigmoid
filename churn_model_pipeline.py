"""
Jupyter-style notebook: churn_model_notebook.ipynb

This file is a single-file, runnable notebook (Python script with cell separators) that executes an end-to-end pipeline:
- Setup & imports
- Load data
- EDA (summary statistics, label distribution, missingness plots)
- Preprocessing & imputation
- Feature engineering & encoding (including out-of-fold target encoding)
- Model training using LightGBM with stratified CV
- Evaluation: ROC-AUC, PR-AUC, Precision@K, calibration plots
- Final model training & artifact saving

Usage: Open this file in a Jupyter environment (or VSCode) and run cell-by-cell. Paths assume uploaded files at '/mnt/data/train (6).csv' and '/mnt/data/train_churn_labels.csv'.

"""

# %%
# Cell 1: Setup & imports
import os
from pathlib import Path
import gc
import json
import joblib
import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (roc_auc_score, average_precision_score, precision_recall_curve,
                             precision_score, recall_score, f1_score, brier_score_loss)
from sklearn.calibration import calibration_curve

import lightgbm as lgb

# Paths
TRAIN_PATH = '/mnt/data/train (6).csv'
LABELS_PATH = '/mnt/data/train_churn_labels.csv'
OUTPUT_DIR = '/mnt/data/churn_notebook_output'
os.makedirs(OUTPUT_DIR, exist_ok=True)

RANDOM_STATE = 42
N_FOLDS = 5
POS_LABEL = 1
NEG_LABEL = -1

print('Libraries loaded')

# %%
# Cell 2: Helper functions

def load_data(train_path=TRAIN_PATH, labels_path=LABELS_PATH):
    train = pd.read_csv(train_path)
    labels = pd.read_csv(labels_path)
    if len(labels) == len(train):
        train['Label'] = labels.iloc[:,0].values
    else:
        raise ValueError('Labels length does not match train length; align by key before proceeding')
    # map labels to 0/1
    train['Label'] = train['Label'].map({POS_LABEL:1, NEG_LABEL:0})
    return train


def plot_missingness(df, top_n=50, save_path=None):
    miss = df.isnull().mean().sort_values(ascending=False).head(top_n)
    plt.figure(figsize=(10,6))
    miss.plot.bar()
    plt.ylabel('Fraction missing')
    plt.title('Top missingness')
    plt.tight_layout()
    if save_path: plt.savefig(save_path, dpi=150)
    plt.show()


def frequency_encoding(df, col):
    freq = df[col].value_counts(dropna=False)
    return df[col].map(freq).astype(float)


def target_encode_oof(train_df, col, target_col='Label', n_splits=N_FOLDS, seed=RANDOM_STATE):
    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    oof = pd.Series(index=train_df.index, dtype=float)
    for tr_idx, val_idx in skf.split(train_df, train_df[target_col]):
        tr, val = train_df.iloc[tr_idx], train_df.iloc[val_idx]
        means = tr.groupby(col)[target_col].mean()
        global_mean = tr[target_col].mean()
        oof.iloc[val_idx] = train_df.iloc[val_idx][col].map(means).fillna(global_mean).astype(float)
    return oof


def eval_preds(y_true, y_proba, top_pct=0.05):
    res = {}
    res['roc_auc'] = roc_auc_score(y_true, y_proba)
    res['pr_auc'] = average_precision_score(y_true, y_proba)
    k = max(int(len(y_true)*top_pct),1)
    idx = np.argsort(y_proba)[::-1][:k]
    res[f'precision_top_{int(top_pct*100)}pct'] = y_true[idx].mean()
    res['brier'] = brier_score_loss(y_true, y_proba)
    return res

# %%
# Cell 3: Load data & quick EDA
print('Loading data...')
df = load_data()
print(df.shape)

df.head()

print('
Label counts:')
print(df['Label'].value_counts())
print('
Label percentages:')
print((df['Label'].value_counts(normalize=True)*100).round(3))

# missingness plot (top 30)
plot_missingness(df, top_n=30, save_path=Path(OUTPUT_DIR)/'missing_top30.png')

# constant cols
const_cols = [c for c in df.columns if df[c].nunique(dropna=False)<=1]
print('Constant cols (sample):', const_cols[:20])

# %%
# Cell 4: Separate features and label, identify types
label_col = 'Label'
X_all = df.drop(columns=[label_col]).copy()
y = df[label_col].copy()

num_cols = X_all.select_dtypes(include=[np.number]).columns.tolist()
cat_cols = X_all.select_dtypes(include=['object','category','bool']).columns.tolist()
print('Numeric cols:', len(num_cols), 'Categorical cols:', len(cat_cols))
print('Sample numeric:', num_cols[:10])
print('Sample categorical:', cat_cols[:10])

# %%
# Cell 5: Drop constant cols and handle missingness
# Drop constant columns
drop_consts = [c for c in X_all.columns if X_all[c].nunique(dropna=False)<=1]
if drop_consts:
    X_all = X_all.drop(columns=drop_consts)
    print(f'Dropped {len(drop_consts)} constant columns')

# Numeric imputer
num_imputer = SimpleImputer(strategy='median')
if num_cols:
    X_all[num_cols] = num_imputer.fit_transform(X_all[num_cols])

# Categorical impute
for c in cat_cols:
    X_all[c] = X_all[c].fillna('__MISSING__').astype(str)

# Save imputer
joblib.dump(num_imputer, Path(OUTPUT_DIR)/'num_imputer.pkl')

# %%
# Cell 6: Basic feature engineering
# 1) Missing flags for cols with >1% missing originally
miss_frac = df.isnull().mean()
miss_cols = miss_frac[miss_frac>0.01].index.tolist()
for c in miss_cols:
    X_all[f'{c}_missing_flag'] = df[c].isnull().astype(int)

# 2) Example ratio of first two numeric columns (if exist)
numeric_now = X_all.select_dtypes(include=[np.number]).columns.tolist()
if len(numeric_now) >= 2:
    a,b = numeric_now[0], numeric_now[1]
    X_all[f'{a}_div_{b}'] = X_all[a] / (X_all[b].replace(0, np.nan))
    X_all[f'{a}_div_{b}'] = X_all[f'{a}_div_{b}'].replace([np.inf,-np.inf], np.nan).fillna(0)

# 3) Frequency encoding for all categorical cols
for c in cat_cols:
    X_all[f'{c}_freq'] = frequency_encoding(X_all, c)

# update feature lists
numeric_feats = X_all.select_dtypes(include=[np.number]).columns.tolist()
cat_feats = [c for c in X_all.columns if c in cat_cols]
print('After FE numeric count:', len(numeric_feats))

# %%
# Cell 7: Target-encoding for high-cardinality categories
high_card_threshold = 20
high_card_cats = [c for c in cat_cols if X_all[c].nunique()>high_card_threshold]
print('High-card categories:', high_card_cats[:20])

for c in high_card_cats:
    te = target_encode_oof(pd.concat([X_all[[c]], y], axis=1).reset_index(drop=True), c, target_col='Label')
    # align index: target_encode_oof returned with index 0..n-1; ensure proper indexing
    te.index = X_all.index
    X_all[f'{c}_te'] = te

# Optionally drop raw high-card columns to reduce cardinality
X_model = X_all.drop(columns=high_card_cats)

print('Final feature count for modeling:', X_model.shape[1])

# %%
# Cell 8: Prepare final feature matrix and scaler
X = X_model.copy()
features = X.columns.tolist()

# Standardize numeric features for logistic; tree models don't need it but it's okay
scaler = StandardScaler()
num_feats_for_scaler = X.select_dtypes(include=[np.number]).columns.tolist()
X[num_feats_for_scaler] = scaler.fit_transform(X[num_feats_for_scaler])

joblib.dump(scaler, Path(OUTPUT_DIR)/'scaler.pkl')

# %%
# Cell 9: LightGBM CV training with OOF
skf = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=RANDOM_STATE)
oof_preds = np.zeros(len(X))
feature_importances = []

for fold, (tr_idx, val_idx) in enumerate(skf.split(X, y)):
    print(f'Fold {fold+1}')
    X_tr, X_val = X.iloc[tr_idx], X.iloc[val_idx]
    y_tr, y_val = y.iloc[tr_idx], y.iloc[val_idx]

    train_set = lgb.Dataset(X_tr, label=y_tr)
    val_set = lgb.Dataset(X_val, label=y_val)

    params = {
        'objective': 'binary',
        'metric': 'auc',
        'boosting_type': 'gbdt',
        'learning_rate': 0.05,
        'num_leaves': 31,
        'seed': RANDOM_STATE,
        'verbosity': -1,
        'feature_pre_filter': False
    }

    model = lgb.train(params, train_set, num_boost_round=5000, valid_sets=[val_set], early_stopping_rounds=100, verbose_eval=200)
    val_pred = model.predict(X_val, num_iteration=model.best_iteration)
    oof_preds[val_idx] = val_pred

    # importances
    imp = pd.DataFrame({'feature': features, 'importance': model.feature_importance(importance_type='gain')})
    imp['fold'] = fold+1
    feature_importances.append(imp)

# aggregate importances
fi_df = pd.concat(feature_importances).groupby('feature')['importance'].mean().reset_index().sort_values('importance', ascending=False)
fi_df.head(50).to_csv(Path(OUTPUT_DIR)/'feature_importance.csv', index=False)

# %%
# Cell 10: Evaluate OOF
metrics = eval_preds(y.values, oof_preds, top_pct=0.05)
print('OOF Metrics:')
print(metrics)

# ROC & PR curve plot
from sklearn.metrics import roc_curve
fpr, tpr, _ = roc_curve(y, oof_preds)
precision, recall, _ = precision_recall_curve(y, oof_preds)

plt.figure(figsize=(6,5))
plt.plot(fpr, tpr, label=f'ROC AUC={metrics["roc_auc"]:.3f}')
plt.xlabel('FPR')
plt.ylabel('TPR')
plt.title('ROC Curve')
plt.legend()
plt.tight_layout()
plt.savefig(Path(OUTPUT_DIR)/'roc_curve.png')
plt.show()

plt.figure(figsize=(6,5))
plt.plot(recall, precision, label=f'PR AUC={metrics["pr_auc"]:.3f}')
plt.xlabel('Recall')
plt.ylabel('Precision')
plt.title('Precision-Recall Curve')
plt.legend()
plt.tight_layout()
plt.savefig(Path(OUTPUT_DIR)/'pr_curve.png')
plt.show()

# %%
# Cell 11: Calibration plot
prob_true, prob_pred = calibration_curve(y, oof_preds, n_bins=10)
plt.figure(figsize=(6,5))
plt.plot(prob_pred, prob_true, marker='o')
plt.plot([0,1],[0,1],'--', color='grey')
plt.xlabel('Predicted probability')
plt.ylabel('True probability')
plt.title('Calibration Curve (OOF)')
plt.tight_layout()
plt.savefig(Path(OUTPUT_DIR)/'calibration_curve.png')
plt.show()

# %%
# Cell 12: Final model training on full data and save
print('Training final model on full data...')
train_set_full = lgb.Dataset(X, label=y)
final_params = {
    'objective': 'binary',
    'metric': 'auc',
    'boosting_type': 'gbdt',
    'learning_rate': 0.03,
    'num_leaves': 31,
    'seed': RANDOM_STATE,
    'verbosity': -1,
    'feature_pre_filter': False
}
final_model = lgb.train(final_params, train_set_full, num_boost_round=1000)

# Save model and list of features
final_model.save_model(str(Path(OUTPUT_DIR)/'final_lgb_model.txt'))
joblib.dump(features, Path(OUTPUT_DIR)/'feature_list.pkl')
print('Final model saved to', OUTPUT_DIR)

# %%
# Cell 13: Threshold selection example (maximize F1 on OOF)
from sklearn.metrics import f1_score
best_f1 = 0
best_thr = 0.5
for thr in np.linspace(0.01,0.99,99):
    preds_bin = (oof_preds >= thr).astype(int)
    f1 = f1_score(y, preds_bin)
    if f1 > best_f1:
        best_f1 = f1
        best_thr = thr
print('Best F1 on OOF:', best_f1, 'at threshold', best_thr)

# save OOF preds
pd.DataFrame({'oof_preds': oof_preds, 'label': y}).to_csv(Path(OUTPUT_DIR)/'oof_preds.csv', index=False)

# %%
# Cell 14: Save artifacts
joblib.dump(final_model, Path(OUTPUT_DIR)/'final_model.pkl')
joblib.dump(scaler, Path(OUTPUT_DIR)/'scaler.pkl')

print('All artifacts saved to', OUTPUT_DIR)

# End of notebook

