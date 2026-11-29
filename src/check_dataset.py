import pandas as pd

fake=pd.read_csv("dataset/Fake.csv")
real=pd.read_csv("dataset/True.csv")

fake["label"]=0
real["label"]=1

data =pd.concat([fake, real],ignore_index=True)

data.to_csv("dataset/news_dataset.csv", index=False)

print("Dataset created successfully!")
print("Total articles:",len(data))
print("Fake:",(data["label"] ==0).sum())
print("Real:",(data["label"] ==1).sum())