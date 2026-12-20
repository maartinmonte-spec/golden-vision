import gzip,io,json,re,sys,time,urllib.request,unicodedata
import xml.etree.ElementTree as ET
SRC='https://epgshare01.online/epgshare01/epg_ripper_ES1.xml.gz'
HOURS=36
def norm(t):
    t=unicodedata.normalize('NFD',str(t).lower());t=''.join(c for c in t if unicodedata.category(c)!='Mn')
    t=re.sub(r'\b(hd|fhd|uhd|sd|4k|hevc|raw|tv)\b',' ',t);t=re.sub(r'[^a-z0-9]+','',t);return t
def ts(s):
    import calendar
    m=re.match(r'(\d{14})\s*([+-]\d{4})?',s);d=time.strptime(m.group(1),'%Y%m%d%H%M%S');u=calendar.timegm(d)
    if m.group(2):
        o=m.group(2);u-=(1 if o[0]=='+' else -1)*(int(o[1:3])*3600+int(o[3:5])*60)
    return u
def run(src_bytes,now=None):
    now=now or int(time.time());lim=now+HOURS*3600
    names={};progs={}
    for ev,el in ET.iterparse(io.BytesIO(src_bytes),events=('end',)):
        if el.tag=='channel':
            cid=el.get('id');names[cid]=[(e.text or '') for e in el.findall('display-name')];el.clear()
        elif el.tag=='programme':
            try:
                s=ts(el.get('start'));e=ts(el.get('stop'))
                if e>now and s<lim:
                    t=(el.findtext('title') or '').strip()
                    if t:progs.setdefault(el.get('channel'),[]).append([s,e,t])
            except Exception:pass
            el.clear()
    out={}
    for cid,pl in progs.items():
        pl.sort()
        for n in names.get(cid,[cid])+[cid.split('.')[0]]:
            k=norm(n)
            if k and k not in out:out[k]=pl
    return {'t':now,'c':out}
if __name__=='__main__':
    raw=urllib.request.urlopen(urllib.request.Request(SRC,headers={'User-Agent':'Mozilla/5.0'}),timeout=120).read()
    try:raw=gzip.decompress(raw)
    except Exception:pass
    j=run(raw);json.dump(j,open('guide_es.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    print(len(j['c']),'canales')
