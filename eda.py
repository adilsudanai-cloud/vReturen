import pandas as pd
import numpy as np

df = pd.read_excel(r'D:\Projects\vReturen\data_raw.xlsx')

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
df = df.rename(columns=cols)

with open(r'D:\Projects\vReturen\eda_report.txt', 'w', encoding='utf-8') as f:
    f.write('=' * 60 + '\n')
    f.write('تقرير استكشاف البيانات - استبيان العودة الطوعية\n')
    f.write('=' * 60 + '\n\n')
    f.write(f'عدد الاستجابات: {len(df)}\n')
    f.write(f'عدد المتغيرات: {len(df.columns)}\n\n')

    f.write('--- المتغيرات الديموغرافية ---\n')
    ages = df['age'].astype(str).str.extract(r'(\d+)')[0]
    ages = pd.to_numeric(ages, errors='coerce')
    f.write(f'العمر - المتوسط: {ages.mean():.1f}, الوسيط: {ages.median():.0f}, المدى: {int(ages.min()):d}-{int(ages.max()):d}\n')

    f.write(f'\nالنوع:\n')
    f.write(f'{df["gender"].value_counts().to_string()}\n')

    f.write(f'\nالحالة الاجتماعية:\n')
    f.write(f'{df["marital_status"].value_counts().to_string()}\n')

    families = df['family_size'].astype(str).str.extract(r'(\d+)')[0]
    families = pd.to_numeric(families, errors='coerce')
    f.write(f'\nعدد أفراد الأسرة - المتوسط: {families.mean():.1f}, الوسيط: {families.median():.0f}\n')

    f.write('\n--- عوامل العودة (1=سبب قوي, 5=غير مؤثر) ---\n')
    factors = ['factor_security', 'factor_cost_living', 'factor_currency', 'factor_no_work', 'factor_family']
    factor_names = ['الحملات الأمنية', 'تكاليف المعيشة', 'ضعف العملة', 'عدم توفر عمل', 'الاستقرار الأسري']
    for fn, fc in zip(factor_names, factors):
        f.write(f'  {fn}: المتوسط={df[fc].mean():.2f}, الوسيط={df[fc].median():.0f}\n')

    f.write('\n--- قرار العودة ---\n')
    f.write(f'هل قرار العودة نهائي؟:\n{df["final_decision"].value_counts().to_string()}\n')
    f.write(f'\nمستوى الأمان (1-5): المتوسط={df["safety_level"].mean():.2f}\n')
    f.write(f'توفر فرص عمل في السودان (1-5): المتوسط={df["job_availability_sudan"].mean():.2f}\n')

    f.write('\n--- العمل في مصر ---\n')
    f.write(f'{df["has_job_egypt"].value_counts().to_string()}\n')

    f.write(f'\n--- مدن العودة ---\n')
    f.write(f'{df["return_city"].value_counts().head(10).to_string()}\n')

print('EDA report saved to eda_report.txt')
