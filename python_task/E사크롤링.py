from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup


# Variable Definition
SHOW_PAGE = 12  #페이지당 출력 갯수
USER_AGENT_NAME = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"


def getWebSpiderData(url):
    retHtml = ""
    options = Options()
    options.add_argument("headless")
    options.add_argument("user-agent={}".format(USER_AGENT_NAME))


    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options) 
    driver.get(url)
    retHtml = driver.page_source
    driver.implicitly_wait(5)
    
    driver .close()
    
    return retHtml


def getAllCountList(html):
    allCount= 0   
    soup = BeautifulSoup(html,'html.parser')    
    allCount = soup.select_one('span.allcount>em')    
    return int(allCount.text.replace(',',''))


def getListUrlMake(url, num):    
    
    makeUrl = url
    startPage = num+1
    endPage = SHOW_PAGE    
    makeUrl = makeUrl.replace('START_PAGE',str(startPage))
    makeUrl =makeUrl.replace('END_PAGE',str(endPage))
    
    return makeUrl




#엔카진단차량링크
defListUrl = "http://www.encar.com/dc/dc_carcheckedlist.do?carType=kor&wtClick_kor=053&TG.R=E1#!%7B%22action%22%3A%22%22%2C%22toggle%22%3A%7B%7D%2C%22layer%22%3A%22%22%2C%22sort%22%3A%22ModifiedDate%22%2C%22page%22%3ASTART_PAGE%2C%22limit%22%3AEND_PAGE%7D"


getListUrl = defListUrl.replace('START_PAGE','1')
getListUrl = getListUrl.replace('END_PAGE',str(SHOW_PAGE))


html  =getWebSpiderData(getListUrl)
allCount = getAllCountList(html)


if allCount == 0 :
    print("Not Found List")
    exit()


totalPage = allCount/SHOW_PAGE


for i in range(int(totalPage)):
    getListUrl = getListUrlMake(defListUrl,i)
    tempHtml = getWebSpiderData(getListUrl)
    soup = BeautifulSoup(tempHtml,'html.parser')    
    
    #상세 화면 링크 추출하기
    detailUrl = soup.select('li>a.link_item._link')
    
    for rows in detailUrl:  
        print("productName:{}".format(rows.select_one('div.cont_thumb>div.area_item>strong.tit_item').text))
        print("price:{}".format(rows.select_one('div.cont_thumb>div.area_item>em.emph_price').text).replace(',','').replace('만원','').replace('원',''))
        print("detailLink:{}".format(rows.get('href')))         
        print("")
        print("")
exit()
