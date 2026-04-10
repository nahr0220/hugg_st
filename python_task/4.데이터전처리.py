import pandas as pd
df=pd.read_excel('C:/Users/kwonys1101/Desktop/2023.04.21_auction_list.xlsx')
df1=df[df['BIDDING_STATUS']!='낙찰'].index
df=df.drop(df1)
df['NEW_PRICE']=df['NEW_PRICE'].fillna(0)
df['NEW_PRICE']=df['NEW_PRICE']/10000
df['MAKE_PRICE']=df['MAKE_PRICE']/10000
df.loc[df['NEW_PRICE'] > 0, 'RESIDUAL'] = df['BIDDING_PRICE']/df['NEW_PRICE']
df.loc[df['NEW_PRICE'] == 0, 'RESIDUAL'] = df['BIDDING_PRICE']/df['MAKE_PRICE']
df=df.dropna(axis=0,subset=['RESIDUAL'])
df['RESIDUAL'] = df['RESIDUAL'].apply(lambda x: "{:.1f}%".format(x * 100))
df.loc[df['NEW_PRICE']==0,'NEW_PRICE'] = df.loc[df['NEW_PRICE']==0,'MAKE_PRICE']
df=df.loc[:,['KIND','MAKER','MODEL','MODEL_DETAIL','GRADE','GRADE_DETAIL','YEARS','KM','NEW_PRICE','BIDDING_PRICE','RESIDUAL']]
df.to_excel('C:/Users/kwonys1101/Desktop/list.xlsx')



#아래 신상무님 피드백(개발자 언어처럼 작성하기) 
import pandas as pd
import openpyxl
import numpy as np




#신규 엑셀 워크시트 생성
wb  = openpyxl.Workbook()
sheet = wb.active


#신규 워크시트 컬럼 정의
sheet.append(["KIND","MAKER","MODEL","MODEL_DETAIL","GRADE","GRADE_DETAIL","YEARS","KM","NEW_PRICE","BIDDING_PRICE","RESIDUAL"])


#기존 엑셀 파일 읽음
df = pd.read_excel('excel_handle/2023.04.21_auction_list.xlsx', sheet_name='2023.04.21_auction_list', engine='openpyxl')
df = df.drop(df[df['BIDDING_STATUS'] != '낙찰'].index)
df.fillna(0, inplace=True)


for index, row in df.iterrows():
    newPrice = 0
    residualValue = 0
   
   
    newPrice = float(row['NEW_PRICE'])
    if float(row['NEW_PRICE']) == 0:
        newPrice = float(row['MAKE_PRICE'])
   
    newPrice =  newPrice/10000
   
    if newPrice != 0:
        residualValue = round(int(row['BIDDING_PRICE'])/(newPrice)*100,1)
       
    print("NEW_PRICE:{0} | MAKE_PRICE:{1} | BIDDING_PRICE:{2} | RESIDUAL: {3} %".format((newPrice),row['MAKE_PRICE'],row['BIDDING_PRICE'],residualValue))
 
    sheet.append([row['KIND']
                ,row['MAKER']
                ,row['MODEL']
                ,row['MODEL_DETAIL']
                ,row['GRADE']
                ,row['GRADE_DETAIL']
                ,row['YEARS']
                ,row['KM']
                ,newPrice
                ,row['BIDDING_PRICE']
                ,residualValue])




wb.save("excel_handle/list2.xlsx")