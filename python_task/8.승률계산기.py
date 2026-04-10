import random
import math
from matplotlib import pyplot as plt
import plotly.express as px
import pandas as pd


inPrice=100000
winPer=40
gameCount = 10
winCount = int(gameCount*(winPer/100))
lossCount = gameCount-winCount


winExecCount = 0
lossExecCount = 0
winCheck = 0
lossCheck = 0


revenue = inPrice


xValue = []
yValue = []
for i in range(gameCount):
    if ( i%2 == 0 and winCheck ==0 ) or lossCheck == 1:
        if winCount > winExecCount:
            winExecCount+=1
            revenue+=inPrice*0.6   #60% 수익
        else:
            winCheck = 1


    if ( i%2 == 1 and lossCheck == 0 ) or winCheck == 1:
        if lossCount > lossExecCount:  
            lossExecCount+=1
            revenue-=inPrice*0.4 # -40% 손실
        else:
            lossCheck = 1
           
    inPrice = revenue  #수익 전액 투자
    # inPrice = revenue*0.5  #수익의 50%만 투자
    print(f"count:{(i+1):,} win:{winExecCount:,} | loss:{lossExecCount:,} | total revenue:{int(revenue):,} ")
    xValue.append(revenue)
    yValue.append(i)
   
#plt.plot(yValue,xValue )
#plt.show()


df = pd.DataFrame({"xValue":xValue,"yValue":yValue})
#켈리공식 (승: 투자금의 60% 수익, 패: 투자금에서 40% 손실)
fig = px.scatter(df, x="xValue", y="yValue", trendline="ols", trendline_options=dict(log_x=True))
fig.show()