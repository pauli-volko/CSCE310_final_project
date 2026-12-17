#script to format data
#load external dataset and add column price_rent

import pandas as pd 

df = pd.read_csv('./Amazon Top 50 Bestselling Books 2009 - 2019.csv')
price_rent = df['Price'] - 2
df.insert(5, 'price_rent', price_rent)
df.to_csv('./data.csv')