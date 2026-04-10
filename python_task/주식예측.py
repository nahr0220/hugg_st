import pandas as pd 
import pandas_datareader as web 
import matplotlib.pyplot as plt
import yfinance as yf
import pystan
from fbprophet import Prophet 
from datetime import datetime 

start = datetime(2019,10,19) 
end = datetime(2023,4,21) 
GS = yf.download("034220.KS",start,end,progress=False)
df = pd.DataFrame({'ds':GS.index,'y':GS['Close']}) 

m = Prophet() 
m.daily_seasonality=True
m.weekly_seasonality=True

m.fit(df) 
future = m.make_future_dataframe(periods=180) 
forecast = m.predict(future) 
m.plot(forecast) 
# m.plot_components(forecast)
plt.show()