import sys
import pandas as pd

RISK_MAP = {'low': ['Low'],
            'moderate': ['Moderate', 'Moderately High'],
            'high': ['High', 'Very High']}

def recommend(appetite):
    df = pd.read_csv('fund_scores.csv')
    grades = RISK_MAP[appetite.strip().lower()]
    return df[df['risk_grade'].isin(grades)].nlargest(3, 'sharpe_ratio')

if __name__ == '__main__':
    appetite = sys.argv[1] if len(sys.argv) > 1 else input('Low / Moderate / High: ')
    print(recommend(appetite).to_string(index=False))
