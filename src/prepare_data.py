import pandas as pd

data =pd.read_csv("dataset/news_dataset.csv")

data =data.dropna(subset=["title","text"])

data["content"]=data["title"]+" "+data["text"]

data = data[["content", "label"]]

data.to_csv("dataset/cleaned_news.csv", index=False)

print("Data preparation completed!")
print("Total articles:",len(data))
print("Fake news:",(data["label"]==0).sum())
print("Real news:",(data["label"]==1).sum())