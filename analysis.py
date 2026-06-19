import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

COLUMN_MAP = None

def get_column_map(df):
    global COLUMN_MAP
    cols = {
        df.columns[0]: 'timestamp',
        df.columns[1]: 'age',
        df.columns[2]: 'gender',
        df.columns[3]: 'marital_status',
        df.columns[4]: 'family_size',
        df.columns[5]: 'return_city',
        df.columns[6]: 'same_region',
        df.columns[7]: 'has_job_egypt',
        df.columns[8]: 'job_type',
        df.columns[9]: 'income',
        df.columns[10]: 'factor_security',
        df.columns[11]: 'factor_cost_living',
        df.columns[12]: 'factor_currency',
        df.columns[13]: 'factor_no_work',
        df.columns[14]: 'factor_family',
        df.columns[15]: 'safety_level',
        df.columns[16]: 'job_availability_sudan',
        df.columns[17]: 'final_decision',
        df.columns[18]: 'comments',
        df.columns[19]: 'email',
        df.columns[20]: 'current_residence'
    }
    COLUMN_MAP = cols
    return cols

def load_data(path):
    df = pd.read_excel(path)
    get_column_map(df)
    return df.rename(columns=COLUMN_MAP)

def clean_data(df):
    d = df.copy()
    ages = d['age'].astype(str).str.extract(r'(\d+)')[0]
    d['age_clean'] = pd.to_numeric(ages, errors='coerce')

    families = d['family_size'].astype(str).str.extract(r'(\d+)')[0]
    d['family_size_clean'] = pd.to_numeric(families, errors='coerce')

    d['has_job_binary'] = d['has_job_egypt'].str.contains('نعم').astype(int)
    d['final_decision_binary'] = d['final_decision'].map({'نعم': 1, 'لا اعلم': 0, 'لا': 0})
    d['gender_binary'] = d['gender'].map({'ذكر': 1, 'أنثى': 0})
    d['same_region_binary'] = d['same_region'].str.contains('نعم').astype(int)
    return d

def compute_statistics(df):
    d = clean_data(df)
    stats = {}

    stats['total_responses'] = len(d)
    stats['avg_age'] = d['age_clean'].mean()
    stats['median_age'] = d['age_clean'].median()
    stats['male_count'] = int(d['gender_binary'].sum())
    stats['female_count'] = int((1 - d['gender_binary']).sum())
    stats['avg_family_size'] = d['family_size_clean'].mean()

    factor_cols = ['factor_security', 'factor_cost_living', 'factor_currency', 'factor_no_work', 'factor_family']
    factor_names = ['الحملات الأمنية', 'تكاليف المعيشة', 'ضعف العملة', 'عدم توفر عمل', 'الاستقرار الأسري']
    factors = {}
    for fn, fc in zip(factor_names, factor_cols):
        factors[fn] = {'mean': d[fc].mean(), 'median': d[fc].median()}
    stats['factors'] = factors

    decision_counts = d['final_decision'].value_counts()
    stats['decision_yes'] = int(decision_counts.get('نعم', 0))
    stats['decision_no'] = int(decision_counts.get('لا', 0))
    stats['decision_unsure'] = int(decision_counts.get('لا اعلم', 0))

    stats['avg_safety'] = d['safety_level'].mean()
    stats['avg_job_sudan'] = d['job_availability_sudan'].mean()
    stats['no_job_egypt'] = int((d['has_job_binary'] == 0).sum())
    stats['has_job_egypt_count'] = int((d['has_job_binary'] == 1).sum())

    stats['top_cities'] = d['return_city'].value_counts().head(10).to_dict()

    return stats

def build_prediction_model(df):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, classification_report
    from sklearn.preprocessing import LabelEncoder

    d = clean_data(df)
    d = d.dropna(subset=['age_clean', 'family_size_clean'])

    feature_cols = [
        'age_clean', 'gender_binary', 'family_size_clean',
        'factor_security', 'factor_cost_living', 'factor_currency',
        'factor_no_work', 'factor_family', 'safety_level',
        'job_availability_sudan', 'has_job_binary', 'same_region_binary'
    ]

    d['marital_encoded'] = LabelEncoder().fit_transform(d['marital_status'].fillna('اخري'))

    X = d[feature_cols + ['marital_encoded']]
    y = d['final_decision_binary']

    from sklearn.impute import SimpleImputer
    imputer = SimpleImputer(strategy='median')
    X = pd.DataFrame(imputer.fit_transform(X), columns=X.columns)

    model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
    if len(X) >= 10:
        X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
        model.fit(X_tr, y_tr)
        y_pred = model.predict(X_te)
        accuracy = accuracy_score(y_te, y_pred)
    else:
        model.fit(X, y)
        accuracy = None

    importances = pd.DataFrame({
        'feature': X.columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)

    return model, accuracy, importances, imputer

def predict_return(model, imputer, data):
    pred = model.predict(data)[0]
    prob = model.predict_proba(data)[0]
    return bool(pred), float(max(prob))
