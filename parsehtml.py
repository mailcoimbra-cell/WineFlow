from bs4 import BeautifulSoup
def read(k):return BeautifulSoup(open('raw/'+k).read(),'html.parser')
def tx(s):return ' '.join(s.stripped_strings)
