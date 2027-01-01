import sys,base64,urllib.request,json
sys.path.insert(0,'scripts')
from afisler import get
for i in [914,15,5156,389,975,490,48139,31056,108,110,46592,7294,445,124611,2204,20123,11902,17078,312849,403300,1092,42229]:
    b=[x for x in get(f'/movie/{i}/images',include_image_language='null').get('backdrops',[]) if x['width']>=1280]
    b.sort(key=lambda x:(-x['vote_average']*min(x['vote_count'],8),-x['vote_count']))
    for x in b[:9]:
        d=urllib.request.urlopen('https://image.tmdb.org/t/p/w300'+x['file_path'],timeout=30).read()
        print('KARE',i,x['file_path'],x['vote_count'],base64.b64encode(d).decode())
