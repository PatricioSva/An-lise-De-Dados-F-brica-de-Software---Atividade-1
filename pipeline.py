"""Synthetic enrollment forecasting, with a chronological holdout."""
import argparse, json, sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parent

def generate(seed=42):
    rng = np.random.default_rng(seed)
    db = sqlite3.connect(':memory:')
    db.executescript((ROOT/'schema.sql').read_text())
    db.executemany('INSERT INTO courses VALUES (?,?)', [(i, f'Course {i}') for i in range(1,4)])
    db.executemany('INSERT INTO teachers VALUES (?,?)', [(i, f'Teacher {i}') for i in range(1,4)])
    student = 0
    for term in range(24):
        for course in range(1,4):
            section = term*3+course
            db.execute('INSERT INTO sections VALUES (?,?,?,?)', (section,course,course,term))
            count = max(0, round(20+5*course+.7*term+(8 if term%2==0 else -8)+rng.normal(0,2)))
            rows = [(student+i+1, f'Student {student+i+1}') for i in range(count)]
            db.executemany('INSERT INTO students VALUES (?,?)', rows)
            db.executemany('INSERT INTO enrollments VALUES (?,?)', [(r[0],section) for r in rows])
            student += count
    db.commit()
    return db

def features(db):
    df = pd.read_sql_query('SELECT s.course_id,s.term,COUNT(e.student_id) AS demand FROM sections s LEFT JOIN enrollments e ON e.section_id=s.id GROUP BY s.id ORDER BY s.term,s.course_id',db)
    for n in (1,2): df[f'lag_{n}'] = df.groupby('course_id').demand.shift(n)
    return df.dropna().reset_index(drop=True)

def experiment(df, cutoff=18):
    train, test = df[df.term<cutoff], df[df.term>=cutoff]
    if train.empty or test.empty: raise ValueError('cutoff must leave train and test rows')
    def matrix(d): return np.column_stack([np.ones(len(d)),d.lag_1,d.lag_2,d.term%2])
    weights = np.linalg.lstsq(matrix(train),train.demand.to_numpy(),rcond=None)[0]
    y = test.demand.to_numpy()
    def metrics(p): return {'mae':float(np.mean(abs(y-p))), 'rmse':float(np.sqrt(np.mean((y-p)**2)))}
    return {'train_terms':[int(train.term.min()),int(train.term.max())], 'test_terms':[int(test.term.min()),int(test.term.max())], 'test_rows':len(test), 'baseline_last_term':metrics(test.lag_1.to_numpy()), 'linear_regression':metrics(np.maximum(0,matrix(test)@weights))}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed',type=int,default=42); parser.add_argument('--output',default='output')
    args=parser.parse_args(); out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    db=generate(args.seed); df=features(db); result=experiment(df); db.close()
    df.to_csv(out/'features.csv',index=False); (out/'metrics.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
