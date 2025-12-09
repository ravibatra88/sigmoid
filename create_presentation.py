from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import os

# Create presentation
prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)

# Define color scheme
TITLE_COLOR = RGBColor(25, 73, 124)  # Dark blue
ACCENT_COLOR = RGBColor(192, 0, 0)   # Red
TEXT_COLOR = RGBColor(51, 51, 51)    # Dark gray

def add_title_slide(prs, title, subtitle):
    """Add title slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(25, 73, 124)
    
    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(1.5))
    title_frame = title_box.text_frame
    title_frame.word_wrap = True
    p = title_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(54)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    
    # Subtitle
    subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.2), Inches(9), Inches(2))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.word_wrap = True
    p = subtitle_frame.paragraphs[0]
    p.text = subtitle
    p.font.size = Pt(24)
    p.font.color.rgb = RGBColor(200, 200, 200)
    
    return slide

def add_content_slide(prs, title, content_list):
    """Add content slide with bullet points"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(255, 255, 255)
    
    # Add title bar
    title_shape = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(1))
    title_shape.fill.solid()
    title_shape.fill.fore_color.rgb = TITLE_COLOR
    title_shape.line.color.rgb = TITLE_COLOR
    
    # Title text
    title_frame = title_shape.text_frame
    title_frame.clear()
    p = title_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    p.space_before = Pt(10)
    
    # Content
    content_box = slide.shapes.add_textbox(Inches(0.75), Inches(1.5), Inches(8.5), Inches(5.5))
    text_frame = content_box.text_frame
    text_frame.word_wrap = True
    
    for idx, item in enumerate(content_list):
        if idx == 0:
            p = text_frame.paragraphs[0]
        else:
            p = text_frame.add_paragraph()
        
        p.text = item
        p.level = 0
        p.font.size = Pt(18)
        p.font.color.rgb = TEXT_COLOR
        p.space_before = Pt(6)
        p.space_after = Pt(6)
    
    return slide

def add_two_column_slide(prs, title, left_content, right_content):
    """Add slide with two columns"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(255, 255, 255)
    
    # Title bar
    title_shape = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(0.9))
    title_shape.fill.solid()
    title_shape.fill.fore_color.rgb = TITLE_COLOR
    title_shape.line.color.rgb = TITLE_COLOR
    
    title_frame = title_shape.text_frame
    title_frame.clear()
    p = title_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    p.space_before = Pt(5)
    
    # Left column
    left_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(4.5), Inches(5.8))
    left_frame = left_box.text_frame
    left_frame.word_wrap = True
    
    for idx, item in enumerate(left_content):
        if idx == 0:
            p = left_frame.paragraphs[0]
        else:
            p = left_frame.add_paragraph()
        p.text = item
        p.font.size = Pt(16)
        p.font.color.rgb = TEXT_COLOR
        p.space_after = Pt(8)
    
    # Right column
    right_box = slide.shapes.add_textbox(Inches(5.2), Inches(1.2), Inches(4.3), Inches(5.8))
    right_frame = right_box.text_frame
    right_frame.word_wrap = True
    
    for idx, item in enumerate(right_content):
        if idx == 0:
            p = right_frame.paragraphs[0]
        else:
            p = right_frame.add_paragraph()
        p.text = item
        p.font.size = Pt(16)
        p.font.color.rgb = TEXT_COLOR
        p.space_after = Pt(8)
    
    return slide

# Slide 1: Title Slide
add_title_slide(prs, 
    "Customer Churn Prediction",
    "Comprehensive Solution Approach & Evaluation Framework")

# Slide 2: Executive Summary
add_content_slide(prs, "Executive Summary", [
    "Binary classification problem: Predicting customer churn",
    "Dataset: 50,000 samples with 230 features",
    "Objective: Identify high-risk churn customers for retention",
    "Target success rate: AUC-ROC >= 0.75, F1-Score >= 0.65",
    "Approach: Data-driven modeling with Bayesian optimization"
])

# Slide 3: Dataset Overview
add_content_slide(prs, "Dataset Overview", [
    "Total Samples: 50,001 (training set)",
    "Features: 230 (195 numeric, 35 categorical)",
    "Target Variable: Binary (-1/1 -> 0/1)",
    "Class Distribution: Imbalanced (analyze via EDA)",
    "Missing Values: Extensive (0-100% per feature)",
    "Constant Features: Present (to be removed)"
])

# Slide 4: Data Quality Issues
add_two_column_slide(prs, "Data Quality Assessment",
    [
        "Missing Values:",
        "- 154 features >90% missing",
        "- Tiered removal strategy",
        "- Imputation for important features",
        "",
        "Outliers & Skewness:",
        "- High variability in magnitudes",
        "- Significant skewness"
    ],
    [
        "Feature Issues:",
        "- Constant columns present",
        "- Near-zero variance features",
        "- High cardinality categoricals",
        "",
        "Solution:",
        "- Automatic detection & removal",
        "- Robust scaling techniques"
    ]
)

# Slide 5: Feature Engineering Strategy
add_content_slide(prs, "Feature Engineering Pipeline", [
    "1. Missing Value Handling",
    "   Tiered removal (>98%) and imputation (median/mode)",
    "",
    "2. Feature Transformation",
    "   StandardScaler for numeric, Cap outliers at 5th/95th percentile",
    "",
    "3. Categorical Encoding",
    "   Frequency encoding, Target encoding, LightGBM native handling",
    "",
    "4. Dimensionality Reduction",
    "   Reduce 230 -> 100-150 features via feature selection"
])

# Slide 6: Missing Value Strategy
add_two_column_slide(prs, "Tiered Missing Value Handling",
    [
        "Removal Strategy:",
        "- >98% missing -> DROP",
        "- 0-1% missing -> DROP",
        "- Keep important columns",
        "",
        "Imputation (1-98%):",
        "- Numeric -> Median",
        "- Categorical -> Mode"
    ],
    [
        "Additional Processing:",
        "- Add missing flags",
        "  (for >1% missing features)",
        "- Create indicators for",
        "  important sparse features",
        "",
        "Expected Result:",
        "- Complete dataset (0 nulls)",
        "- Preserved signal features"
    ]
)

# Slide 7: Model Selection
add_content_slide(prs, "Model Selection Framework", [
    "Primary Model: LightGBM",
    "  Fast, handles high-dim data, native categorical support",
    "",
    "Alternative Models: XGBoost, Random Forest",
    "  Ensemble alternatives for comparison",
    "",
    "Baseline: Logistic Regression",
    "  Reference point for improvement",
    "",
    "Class Imbalance Handling:",
    "  Stratified K-Fold CV, Class weights, Threshold optimization"
])

# Slide 8: Hyperparameter Optimization
add_content_slide(prs, "Bayesian Hyperparameter Tuning", [
    "Method: Optuna with TPE Sampler",
    "",
    "Search Space:",
    "- learning_rate: [0.001, 0.1]",
    "- num_leaves: [15, 127]",
    "- max_depth: [3, 20]",
    "- Regularization (L1/L2): [1e-6, 10]",
    "",
    "Optimization: 50 trials with early stopping"
])

# Slide 9: Evaluation Metrics
add_two_column_slide(prs, "Performance Metrics",
    [
        "Primary Metrics:",
        "",
        "1. AUC-ROC: 0.75+",
        "   Threshold-independent",
        "   Class imbalance robust",
        "",
        "2. F1-Score: 0.65+",
        "   Balance Precision & Recall",
        "   Business cost consideration"
    ],
    [
        "Secondary Metrics:",
        "",
        "3. Recall: >=0.70",
        "   Capture high-risk churners",
        "   Minimize missed opportunities",
        "",
        "4. Precision: >=0.60",
        "   Reduce false alarms",
        "   Focus retention budget"
    ]
)

# Slide 10: Cross-Validation Strategy
add_content_slide(prs, "Model Evaluation Framework", [
    "Stratified 5-Fold Cross-Validation:",
    "- Maintains class distribution in each fold",
    "- Provides 5 independent model evaluations",
    "- Reports mean +/- std of performance metrics",
    "",
    "Out-Of-Fold (OOF) Predictions:",
    "- Unbiased predictions on entire training set",
    "- Used for final metric calculations",
    "- Enables threshold optimization and calibration"
])

# Slide 11: Feature Analysis
add_content_slide(prs, "Feature Analysis & Selection", [
    "Numeric Features:",
    "- Correlation analysis with target",
    "- Remove highly correlated pairs (>0.95)",
    "",
    "Categorical Features:",
    "- Chi-square test for independence",
    "- Select significant features (p < 0.05)",
    "",
    "Feature Importance:",
    "- LightGBM gain-based importance",
    "- Aggregate across CV folds"
])

# Slide 12: Implementation Timeline
add_two_column_slide(prs, "Project Timeline",
    [
        "Phase 1: Data Preparation",
        "Timeline: 2-3 days",
        "- Load & explore data",
        "- Handle missing values",
        "- Feature engineering",
        "",
        "Phase 2: Preprocessing",
        "Timeline: 1-2 days",
        "- Encoding & scaling",
        "- Dimensionality reduction"
    ],
    [
        "Phase 3: Modeling",
        "Timeline: 3-4 days",
        "- Hyperparameter tuning",
        "- Model training & CV",
        "- Performance evaluation",
        "",
        "Phase 4: Production",
        "Timeline: 2-3 days",
        "- Final model training",
        "- Artifact preparation",
        "- Documentation"
    ]
)

# Slide 13: Success Criteria
add_content_slide(prs, "Success Criteria & Benchmarks", [
    "Minimum Targets:",
    "- AUC-ROC: >= 0.75",
    "- F1-Score: >= 0.65",
    "- Recall: >= 0.70 (critical for churn)",
    "- Precision: >= 0.60",
    "",
    "Validation:",
    "- Consistent performance across CV folds",
    "- No significant overfitting detected",
    "- Business metric improvement validated"
])

# Slide 14: Key Recommendations
add_content_slide(prs, "Key Recommendations", [
    "1. Prioritize Recall: Minimize missed churners",
    "",
    "2. Monitor Calibration: Ensure probability estimates reliable",
    "",
    "3. Regular Retraining: Update model with new customer behavior",
    "",
    "4. Feature Monitoring: Track feature drift over time",
    "",
    "5. Cost Analysis: Align thresholds with retention costs",
    "",
    "6. Business Integration: Deploy with appropriate SLAs"
])

# Slide 15: Next Steps
add_content_slide(prs, "Next Steps", [
    "Execute data preprocessing pipeline",
    "",
    "Perform feature analysis & selection",
    "",
    "Run Bayesian hyperparameter optimization",
    "",
    "Train and evaluate LightGBM models",
    "",
    "Generate predictions and insights",
    "",
    "Deploy and monitor in production"
])

# Save presentation
prs.save('Classification_Solution_Approach.pptx')
print("Success! Presentation created:")
print("  File: Classification_Solution_Approach.pptx")
print("  Slides: 15")
print("  Format: Professional PowerPoint")
