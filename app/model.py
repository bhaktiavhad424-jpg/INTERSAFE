from sklearn.ensemble import RandomForestClassifier
import pandas as pd
def train_model():
    # Sample training - real MCA sample se train karo
    data={'age':[4,5,0,1,6,0],'directors':[2,3,1,1,2,1],'filings_missing':[0,0,3,2,0,4],'label':[0,0,1,1,0,1]}
    df=pd.DataFrame(data)
    m=RandomForestClassifier(n_estimators=100, random_state=42)
    m.fit(df[['age','directors','filings_missing']], df['label'])
    return m
