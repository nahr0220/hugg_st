import pandas as pd

df = pd.read_excel("E:/이노텍워클.xlsx",sheet_name='15')


import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from wordcloud import WordCloud
from PIL import Image

def color_func(word, font_size, position,orientation,random_state=None, **kwargs):
    return("hsl({:d},{:d}%, {:d}%)".format(np.random.randint(15,22),np.random.randint(10,40),np.random.randint(20,80)))
pos = mpl.cm.Blues(np.linspace(0,1,10))
# the darker part of the matrix is selected for readability
pos = mpl.colors.ListedColormap(pos[-10:,:-1])


if __name__ == '__main__': # 기본
    circle = np.array(Image.open("E:\RSN\파이썬\워드클라우드\워드클라우드 코드 및 파일 전달_220328_SB/dry-clean.png"))  # 마스킹 이미지 주소
   
    data = df
   
    data_dict = data.set_index('keyword')['COUNT'].to_dict() # DF -> DICT   #index는 키워드 들어있는 열 이름, keyword는 해당 키워드 빈도수 들어있는 열이름 적어주세요
       
    wc = WordCloud(font_path='E:\RSN\파이썬\워드클라우드\워드클라우드 코드 및 파일 전달_220328_SB/NanumSquare.ttf', #사용하려는 폰트 주소
                   background_color='white',
                   width=200,
                   height=200,
                   max_font_size=70, #최대 큰 폰트 사이즈
                   colormap= pos, #폰트색
                   prefer_horizontal=1,# 가로세로 섞이지 않고 가로로만 써지게 조정
                   max_words = 105, #최대 몇개까지 그릴건지
                    mask = circle #무슨 모양으로 만들건지. 아까 설정한 이미지 변수를 워드클라우드 함수안에 넣는과정
                                      )
                   
   
    wc = wc.generate_from_frequencies(data_dict)
    recolor = wc.recolor(color_func=color_func, random_state=True)
   
    fig=plt.figure(figsize=(15,10))
    plt.imshow(wc, interpolation="lanczos")
    plt.axis('off')
    plt.figure(figsize = (20,20))
    plt.show()
    fig.savefig('E:/이노텍_아이폰15.png', bbox_inches='tight') # 사진저장
   
   
   
    text = open('')
