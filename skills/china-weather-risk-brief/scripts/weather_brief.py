#!/usr/bin/env python3
"""China travel and operations weather screen. Python 3.9+."""
import argparse, json, os, time
from pathlib import Path
from datetime import datetime, timedelta, timezone, date
from urllib.parse import urlencode
from urllib.request import urlopen
from statistics import mean

CITIES = dict(zip("北京 南京 哈尔滨 广州 上海 深圳 杭州 苏州 天津 重庆 成都 西安 武汉 长沙 郑州 沈阳 长春 济南 青岛 合肥 福州 厦门 南昌 南宁 昆明 贵阳 海口 石家庄 太原 兰州 西宁 银川 乌鲁木齐 呼和浩特 拉萨 大连 宁波 香港 澳门 台北".split(),
"39.9,116.4 32.06,118.8 45.75,126.63 23.13,113.26 31.23,121.47 22.54,114.06 30.27,120.15 31.3,120.58 39.12,117.2 29.56,106.55 30.57,104.07 34.26,108.94 30.59,114.3 28.23,112.94 34.75,113.62 41.8,123.43 43.82,125.32 36.65,117 36.07,120.38 31.82,117.23 26.08,119.3 24.48,118.09 28.68,115.86 22.82,108.32 25.04,102.71 26.65,106.63 20.04,110.2 38.04,114.51 37.87,112.55 36.06,103.83 36.62,101.78 38.47,106.23 43.82,87.62 40.84,111.75 29.65,91.12 38.91,121.61 29.87,121.55 22.32,114.17 22.2,113.55 25.03,121.56".split()))
FIELDS = 'temperature_2m_max,temperature_2m_min,precipitation_sum,snowfall_sum,wind_gusts_10m_max,temperature_2m_mean'
MODELS = ['ecmwf_ifs025','gfs_seamless']
TZ = timezone(timedelta(hours=8))
def fetch(host, path, **params):
    if os.getenv('OPEN_METEO_KEY'):
        host = 'customer-' + host
        params['apikey'] = os.environ['OPEN_METEO_KEY']
    for attempt in range(2):
        try:
            with urlopen(f'https://{host}.open-meteo.com/v1/{path}?'+urlencode(params), timeout=60) as f:
                return json.load(f)
        except (OSError, ValueError):
            if attempt:
                raise ValueError(host+' unavailable') from None
            time.sleep(2)

def climate(lat, lon):
    cache = Path.home()/'.cache/china-weather-risk-brief'/f'era5-{lat}-{lon}-1991-2020.json'
    if cache.exists():
        return json.loads(cache.read_text())
    d = fetch('archive-api','archive',latitude=lat,longitude=lon,start_date='1991-01-01',
              end_date='2020-12-31',daily='temperature_2m_mean',models='era5',timezone='Asia/Shanghai')['daily']
    groups = {}
    for day,v in zip(d['time'],d['temperature_2m_mean']):
        if v is not None:
            groups.setdefault(day[5:],[]).append(v)
    result = {k:mean(v) for k,v in groups.items() if len(v)==30}
    if len(result)!=365:
        raise ValueError('incomplete ERA5')
    result['02-29'] = mean([result['02-28'],result['03-01']])
    cache.parent.mkdir(parents=True,exist_ok=True)
    cache.write_text(json.dumps(result))
    return result

def locate(place):
    point = CITIES.get(place.removesuffix('市'),place).replace('，',',')
    if ',' in point:
        a,b = map(float,point.split(','))
        if -90<=a<=90 and -180<=b<=180:
            return a,b
        raise ValueError('invalid latitude,longitude')
    results = fetch('geocoding-api','search',name=place,countryCode='CN',language='zh',count=5).get('results',[])
    if len(results)!=1:
        raise ValueError('ambiguous or unknown city, use latitude,longitude')
    return results[0]['latitude'],results[0]['longitude']

def assess(row):
    hi,lo,rain,snow,gust,avg = row['values']
    a,b,c = row['drops']
    red = [lo<=-15,a>=8 or b>=10 or c>=12,rain>=50,snow>=5,gust>=75]
    yellow = [lo<=0,a>=4 or b>=6 or c>=8,rain>=10,snow>0,gust>=40]
    row['risk'] = '红' if any(red) else '黄' if any(yellow) else '绿'
    row['flags'] = [s for s,v in zip(['低温','降温','降水','雪','阵风'],yellow) if v]
    if lo<=1 and rain>0:
        row['flags'].append('湿滑')
        if row['risk']=='绿':
            row['risk']='黄'

def report(place,today):
    lat,lon = locate(place)
    d = fetch('api','forecast',latitude=lat,longitude=lon,models=','.join(MODELS),
              daily=FIELDS,timezone='Asia/Shanghai',past_days=3,forecast_days=7)['daily']
    assert_dates = [str(today+timedelta(days=n)) for n in range(-3,7)]
    if d['time']!=assert_dates:
        raise ValueError('forecast dates mismatch')
    normals = climate(lat,lon)
    days = []
    for i in range(3,10):
        day = d['time'][i]
        normal = normals[day[5:]]
        rows = {}
        for model in MODELS:
            vals = [d[k+'_'+model][i] for k in FIELDS.split(',')]
            low = d['temperature_2m_min_'+model]
            if None in vals+low[i-3:i]:
                raise ValueError(day+' missing '+model)
            rows[model] = dict(values=vals,drops=[round(low[i-n]-low[i],1) for n in (1,2,3)],
                               anomaly=round(vals[-1]-normal,1))
            assess(rows[model])
        rr = list(rows.values())
        days.append(dict(date=day,normal=round(normal,2),models=rows,
                         risk=max((r['risk'] for r in rr),key='绿黄红'.index),
                         flags=sorted(set(sum([r['flags'] for r in rr],[]))),
                         low=min(r['values'][1] for r in rr),high=max(r['values'][0] for r in rr)))
    return dict(place=place,lat=lat,lon=lon,days=days,
                links=[f'https://www.windy.com/?{lat},{lon},8',f'https://www.ventusky.com/?p={lat};{lon};8','https://caiyunapp.com/'])

def advice(r,trip):
    flags = r['flags']
    out = []
    if trip:
        out.append('厚外套、帽手套' if r['low']<=5 else '分层穿衣' if r['low']<18 else '轻便透气')
        if any(x['values'][2]>0 or x['values'][3]>0 for x in r['models'].values()):
            out.append('带雨具、穿防滑鞋')
        if r['risk']!='绿':
            out.append('留换乘余量，向航司和12306核对延误')
    else:
        if '低温' in flags or '降温' in flags:
            out.append('管线保温、查防冻液')
        if set(flags)&{'降水','雪','湿滑'}:
            out.append('查排水和桥面结冰，备绕行线')
        if '阵风' in flags:
            out.append('复测吊装点风速、固定围挡')
        out.append({'红':'立即复核停工或暂缓发车条件','黄':'班前复核','绿':'例行巡检'}[r['risk']])
    return '，'.join(out)

def markdown(data,focus,trip):
    sites = data['sites']
    lines = ['# '+('出行风险卡' if trip else '施工与物流日报')+' · '+focus,
             data['retrieved']+' 北京时间｜模型筛查，非官方预警。绿级仍需核对现场。','']
    for s in sites:
        if 'error' in s:
            lines.append(s['place']+' 灰 · '+s['error'])
            continue
        r = next(x for x in s['days'] if x['date']==focus)
        lines.append(f"- {s['place']} **{r['risk']}** {r['low']}～{r['high']}°C {'/'.join(r['flags'])} · "+advice(r,trip))
    if not trip:
        lines.append('\n值班负责人____ 复核时间____ 管制/停工决定____ 备选路线____ 回执____')
    lines += ['', '|地点|'+'|'.join(str(date.fromisoformat(data['today'])+timedelta(days=i))[5:] for i in range(7))+'|','|---|'+'---|'*7]
    for s in sites:
        lines.append('|'+s['place']+'|'+'|'.join([r['risk']+''.join(r['flags']) for r in s.get('days',[])] or ['灰']*7)+'|')
    for s in sites:
        if 'error' in s:
            continue
        lines += ['',f"## {s['place']} ({s['lat']}, {s['lon']})",' · '.join(f'[{n}]({u})' for n,u in zip(['Windy','Ventusky','彩云天气'],s['links'])),'',
                  '|日期|模型|级|高/低 °C|降水 mm|雪 cm|阵风 km/h|均温/常年/距平 °C|低温降幅 24/48/72h °C|','|---|'*9]
        for r in s['days']:
            for m,x in r['models'].items():
                h,l,p,sn,g,t = x['values']
                lines.append(f"|{r['date']}|{m.split('_')[0].upper()}|{x['risk']}|{h}/{l}|{p}|{sn}|{g}|{t}/{r['normal']}/{x['anomaly']}|"+'/'.join(map(str,x['drops']))+'|')
    return '\n'.join(lines+['','来源 [Open-Meteo](https://open-meteo.com/) · ECMWF IFS / NOAA GFS / Copernicus ERA5 · CC BY 4.0 · 本地计算分级与距平',''])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('places',nargs='*')
    ap.add_argument('--trip',action='store_true')
    ap.add_argument('--date',type=date.fromisoformat)
    ap.add_argument('--file',type=Path)
    ap.add_argument('--out',default='brief')
    args = ap.parse_args()
    today = datetime.now(TZ).date()
    focus = args.date or today
    places = args.places + (args.file.read_text(encoding='utf-8-sig').splitlines() if args.file else [])
    places = [p.strip() for p in places if p.strip()]
    if not places or (args.trip and len(places)!=2) or not 0<=(focus-today).days<7:
        ap.error('Provide locations (two for --trip), date within next seven days including today')
    sites = []
    for p in places:
        name,sep,point = p.partition('=')
        if any(c in p for c in '|[]<>\n\r'):
            ap.error('invalid label')
        try:
            site = report(point if sep else name,today)
            site['place'] = name
        except (ValueError,KeyError,IndexError,TypeError,OSError) as exc:
            site = dict(place=name,error=str(exc) if type(exc)==ValueError else '数据不完整，请复核')
        sites.append(site)
    data = dict(today=str(today),retrieved=datetime.now(TZ).isoformat(timespec='seconds'),
                focus=str(focus),sites=sites,source='Open-Meteo CC BY 4.0 / ECMWF / NOAA / ERA5')
    md = markdown(data,str(focus),args.trip)
    Path(args.out+'.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    Path(args.out+'.md').write_text(md,encoding='utf8')
    print(md)
    return int(any('error' in s for s in sites))

if __name__=='__main__':
    raise SystemExit(main())
