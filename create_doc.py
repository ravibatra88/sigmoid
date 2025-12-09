from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

doc = Document()
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

title = doc.add_heading('Classification Problem: Churn Prediction', 0)
title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

subtitle = doc.add_paragraph('Solution Approach & Evaluation Framework')
subtitle.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
subtitle_format = subtitle.runs[0]
subtitle_format.font.size = Pt(14)
subtitle_format.font.italic = True

doc.add_paragraph()

doc.add_heading('EXECUTIVE SUMMARY', 1)
doc.add_paragraph('This document presents a comprehensive solution approach for a binary classification problem involving customer churn prediction. The analysis is based on 50,000 training samples with 230 features and includes detailed data exploration, preprocessing strategy, model selection, and evaluation framework.')

doc.add_heading('1. DATASET OVERVIEW', 1)
table = doc.add_table(rows=8, cols=2)
table.style = 'Light Grid Accent 1'
table_cells = table.rows[0].cells
table_cells[0].text = 'Metric'
table_cells[1].text = 'Value'

data = [
    ['Number of Samples', '50,001'],
    ['Number of Features', '230'],
    ['Feature Types', 'Numeric (195) & Categorical (35)'],
    ['Target Variable', 'Binary: -1 (Negative), 1 (Positive/Churn)'],
    ['Missing Values', 'Extensive (varies by feature, 0-100%)'],
    ['Data Characteristics', 'High-dimensional, mixed types, sparse'],
    ['Problem Type', 'Binary Classification (Imbalanced likely)']
]

for i, row_data in enumerate(data, 1):
    cells = table.rows[i].cells
    cells[0].text = row_data[0]
    cells[1].text = row_data[1]

doc.add_heading('2. DATA QUALITY ASSESSMENT', 1)
doc.add_heading('2.1 Missing Values', 2)
doc.add_paragraph('The dataset contains extensive missing values across multiple features:')
for bullet_text in [
    'Majority of features have >30% missing values',
    'Some features have >75% missing data (candidates for removal)',
    'Missing pattern varies significantly across features',
    'No duplicate rows detected in preliminary analysis'
]:
    doc.add_paragraph(bullet_text, style='List Bullet')

doc.add_heading('2.2 Feature Characteristics', 2)
doc.add_paragraph('Numeric features exhibit:')
for bullet_text in [
    'High variability in magnitudes (ranges from <1 to >1M)',
    'Significant skewness in many distributions',
    'Presence of zero-inflated features (>50% zeros)',
    'Multiple features with outliers'
]:
    doc.add_paragraph(bullet_text, style='List Bullet')

doc.add_paragraph()
doc.add_paragraph('Categorical features exhibit:')
for bullet_text in [
    'High cardinality (many unique values)',
    'Imbalanced distributions within categories',
    'Missing values in categorical features'
]:
    doc.add_paragraph(bullet_text, style='List Bullet')

doc.add_heading('3. FEATURE ENGINEERING STRATEGY', 1)
doc.add_heading('3.1 Missing Value Handling', 2)
doc.add_paragraph('A tiered approach based on missing value percentage:')
table2 = doc.add_table(rows=4, cols=3)
table2.style = 'Light Grid Accent 1'
headers = table2.rows[0].cells
headers[0].text = 'Missing %'
headers[1].text = 'Approach'
headers[2].text = 'Rationale'

impute_data = [
    ['<10%', 'Mean/Median (or Mode for categorical)', 'Minimal information loss'],
    ['10-30%', 'KNN Imputation (k=5)', 'Leverages neighborhood information'],
    ['>50%', 'Drop or MICE + Missing Indicator', 'Too much missing data'],
]

for i, row_data in enumerate(impute_data, 1):
    cells = table2.rows[i].cells
    cells[0].text = row_data[0]
    cells[1].text = row_data[1]
    cells[2].text = row_data[2]

doc.add_heading('3.2 Transformation & Scaling', 2)
for bullet_text in [
    'Log transformation (log(x+1)) for right-skewed features',
    'Box-Cox or Yeo-Johnson transformation for automatic normalization',
    'StandardScaler for linear models (normalize features)',
    'Winsorization (cap at 5th/95th percentiles) for outlier-prone models'
]:
    doc.add_paragraph(bullet_text, style='List Bullet')

doc.add_heading('3.3 Categorical Encoding', 2)
table3 = doc.add_table(rows=4, cols=2)
table3.style = 'Light Grid Accent 1'
headers = table3.rows[0].cells
headers[0].text = 'Cardinality'
headers[1].text = 'Encoding Method'

enc_data = [
    ['<10 unique values', 'One-Hot Encoding'],
    ['10-100 unique values', 'Ordinal or Target Encoding'],
    ['>100 unique values', 'Target Encoding or Frequency Encoding'],
]

for i, row_data in enumerate(enc_data, 1):
    cells = table3.rows[i].cells
    cells[0].text = row_data[0]
    cells[1].text = row_data[1]

doc.add_heading('3.4 Dimensionality Reduction', 2)
doc.add_paragraph('Reduce 230 features to 100-150 most predictive:')
for bullet_text in [
    'Remove near-zero variance features (var < 0.01)',
    'Remove highly correlated pairs (correlation > 0.95)',
    'Feature selection via mutual information or model importance',
    'PCA for optional secondary reduction (95% variance)'
]:
    doc.add_paragraph(bullet_text, style='List Bullet')

doc.add_heading('4. MODEL SELECTION FRAMEWORK', 1)
doc.add_heading('4.1 Recommended Models (Priority Order)', 2)
table4 = doc.add_table(rows=4, cols=3)
table4.style = 'Light Grid Accent 1'
headers = table4.rows[0].cells
headers[0].text = 'Rank'
headers[1].text = 'Model'
headers[2].text = 'Rationale'

model_data = [
    ['1', 'LightGBM/XGBoost', 'Best on high-dimensional data; handles missing values natively'],
    ['2', 'Random Forest', 'Robust to outliers; interpretable feature importance'],
    ['3', 'Logistic Regression', 'Baseline model; interpretability for stakeholders'],
]

for i, row_data in enumerate(model_data, 1):
    cells = table4.rows[i].cells
    cells[0].text = row_data[0]
    cells[1].text = row_data[1]
    cells[2].text = row_data[2]

doc.add_heading('4.2 Class Imbalance Handling', 2)
for bullet_text in [
    'Use stratified k-fold cross-validation',
    'Apply class weights (scale_pos_weight for XGBoost)',
    'Consider SMOTE for synthetic minority oversampling',
    'Optimize decision threshold based on business costs'
]:
    doc.add_paragraph(bullet_text, style='List Bullet')

doc.add_heading('5. SUCCESS CRITERIA & TARGET METRICS', 1)
doc.add_heading('5.1 Performance Targets', 2)
table5 = doc.add_table(rows=5, cols=3)
table5.style = 'Light Grid Accent 1'
headers = table5.rows[0].cells
headers[0].text = 'Metric'
headers[1].text = 'Minimum'
headers[2].text = 'Desired'

metric_data = [
    ['AUC-ROC', '0.75', '0.85+'],
    ['F1-Score', '0.65', '0.75+'],
    ['Recall', '0.70', '0.80+'],
    ['Precision', '0.60', '0.75+'],
]

for i, row_data in enumerate(metric_data, 1):
    cells = table5.rows[i].cells
    cells[0].text = row_data[0]
    cells[1].text = row_data[1]
    cells[2].text = row_data[2]

doc.add_paragraph()
doc.add_paragraph('Rationale: High recall (70%+) catches most churners. Moderate precision reflects acceptable retention costs. F1-Score balances both metrics.')

doc.add_heading('5.2 Model Stability Criteria', 2)
for bullet_text in [
    'Fold-to-fold F1 variation: <10%',
    'CV F1 within 5% of test F1 (avoid overfitting)',
    'AUC variance across folds: <0.05'
]:
    doc.add_paragraph(bullet_text, style='List Bullet')

doc.add_heading('6. PERFORMANCE METRICS SELECTION', 1)
doc.add_heading('6.1 Primary Metrics', 2)

metrics = [
    ('AUC-ROC', 'Threshold-independent. Robust to class imbalance. Represents probability of correctly ranking positive over negative.'),
    ('F1-Score', 'Harmonic mean of Precision and Recall. Balances both metrics. Better than accuracy for imbalanced classes.'),
    ('Recall', 'Of actual churners, what % identified? Critical for revenue retention. Minimizes missed opportunities.'),
    ('Precision', 'Of predicted churners, what % are correct? Controls retention costs. Minimizes wasteful efforts.'),
]

for metric, desc in metrics:
    doc.add_paragraph(metric, style='Heading 3')
    doc.add_paragraph(desc)

doc.add_heading('6.2 Why Not Accuracy?', 2)
doc.add_paragraph('Accuracy is unreliable for imbalanced classes. A naive model predicting all negatives could achieve high accuracy while missing all churners.')

doc.add_heading('7. DATA PREPROCESSING PIPELINE', 1)
pipeline = [
    'Data Validation - Confirm labels, check for leakage, validate ranges',
    'Missing Value Imputation - Tiered strategy per feature',
    'Outlier Handling - Winsorization for linear models; skip for trees',
    'Feature Transformation - Log, Box-Cox for skewed features',
    'Categorical Encoding - One-Hot or Target Encoding',
    'Feature Selection - Remove low-variance and high-correlation features',
    'Final Scaling - StandardScaler for linear models',
]

for i, step in enumerate(pipeline, 1):
    doc.add_paragraph(f'{i}. {step}', style='List Bullet')

doc.add_heading('8. MODEL EVALUATION FRAMEWORK', 1)
doc.add_heading('8.1 Train-Test Split', 2)
doc.add_paragraph('Stratified 80-20 split maintaining class distribution:')
for bullet_text in ['Use stratify=y in train_test_split', 'Verify class ratios match', 'Set random_state=42']:
    doc.add_paragraph(bullet_text, style='List Bullet')

doc.add_heading('8.2 Cross-Validation', 2)
doc.add_paragraph('Stratified 5-Fold CV:')
for bullet_text in ['Maintains class balance per fold', 'Provides robust metric estimates', 'Detects overfitting']:
    doc.add_paragraph(bullet_text, style='List Bullet')

doc.add_heading('8.3 Hyperparameter Tuning', 2)
doc.add_paragraph('Bayesian Optimization or GridSearchCV focusing on:')
for bullet_text in ['Learning rate (0.01-0.1)', 'Max depth (3-7)', 'N estimators (100-300)']:
    doc.add_paragraph(bullet_text, style='List Bullet')

doc.add_heading('9. IMPLEMENTATION ROADMAP', 1)
roadmap = [
    ('Phase 1: Data Exploration', '1-2 days'),
    ('Phase 2: Preprocessing', '2-3 days'),
    ('Phase 3: Model Development', '3-4 days'),
    ('Phase 4: Evaluation & Optimization', '2-3 days'),
    ('Phase 5: Deployment & Validation', '1-2 days'),
]

for phase, duration in roadmap:
    doc.add_paragraph(f'{phase} ({duration})', style='List Bullet')

doc.add_heading('10. KEY RECOMMENDATIONS', 1)
for rec in [
    'Prioritize Recall (75%+): Missing churners is costlier than false retention efforts',
    'Implement stratified CV: Ensure consistent class balance across train/test',
    'Use ensemble methods: Combine LightGBM, XGBoost, and RandomForest predictions',
    'Optimize threshold: Align decision boundary with business cost structure',
    'Feature engineering: Create domain-relevant ratios and interaction terms',
    'Monitor calibration: Ensure predicted probabilities match real frequencies',
    'Plan for production: Implement model monitoring and retraining pipeline',
]:
    doc.add_paragraph(rec, style='List Bullet')

doc.add_heading('CONCLUSION', 1)
doc.add_paragraph('This comprehensive approach addresses churn prediction challenges through thoughtful data handling, model selection, and evaluation. Success depends on class imbalance management, feature engineering, and business-aligned metrics. By following these recommendations, we can develop a robust, interpretable model that drives business value.')

doc.save('Classification_Solution_Approach.docx')
print('✓ Word document created: Classification_Solution_Approach.docx')
