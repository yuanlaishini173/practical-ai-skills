---
name: china-weather-risk-brief
description: Compare ECMWF and GFS for seven days in China. Use for travel packing, cold snaps, snow, site work and route planning. 中国出行、施工和物流多城气象风险日报。
---

# 中国出行与施工气象研判 / China weather risk brief

从本目录运行 Python 3.9+，无需安装包。按用户语言概括结果，先报日期、地点、触发原因和行动。只生成草稿。
Run from this folder with Python 3.9+ and no packages. Summarize in the user's language, leading with date, location, triggers and action. Draft only.

## 个人 / Travel

把“明天北京到南京”转换为北京时间的具体日期。省略日期默认今天。只接受今天起七天内的日期。按出发、到达顺序列两地，跨日时分别核对两天。提示穿衣、防滑、向航空公司和铁路 12306 核实班次，不推算延误概率。
Resolve relative dates in China time. Use origin then destination. For overnight trips check both dates. Include clothing, traction and carrier checks. Weather alone cannot confirm delays.

```sh
python3 scripts/weather_brief.py --trip 北京 南京 --out trip
python3 scripts/weather_brief.py --trip 39.9,116.4 32.06,118.8 --date YYYY-MM-DD --out dated
```

Replace YYYY-MM-DD with a date in the current window. 示例日期须替换。

## 企业 / Operations

```sh
python3 scripts/weather_brief.py 北京 南京 哈尔滨 广州 --out cities
python3 scripts/weather_brief.py --file sites.txt --out route
```

UTF-8 每行一个点，按线路顺序填写，例如下列三行。只查节点，不覆盖路段。不把客户名、受限坐标交给外部服务。内置 40 城，其他地名由 Open-Meteo Geocoding 查找，重名请用纬度,经度。
Use one point per line. Only listed stops are screened. Keep restricted coordinates offline. Labels stay local. Check returned coordinates, especially for geocoded names.

```text
起点=北京
中转=济南
工地A=32.06,118.8
```

将生成的 Markdown 表格前摘要用作企微、飞书、钉钉日报，另附七日矩阵。群聊不支持表格时只贴摘要。按红、黄、绿列出负责人和复核时间。红级请现场负责人按当地预警、实测、设备限值及项目预案核查停工或缓发，必要时先隔离危险区域。低温查管线保温，雨雪查桥面与绕行，阵风查高处和吊装。不得自动发停工令。
Use the summary above the matrix for WeCom, Feishu or DingTalk. Assign an owner and check time. Red prompts a supervisor review against local alerts, measurements, equipment limits and site plans. Check freeze protection, bridges, detours and lifting conditions. Never automate shutdowns.

## 口径 / Reading the output

- 输出同名前缀 .md 和 .json，重跑会覆盖。JSON values 顺序为最高、最低、总降水、雪、最大阵风、均温。Units in order are °C, °C, mm including snow water equivalent, cm of snowfall, km/h and °C. Never add snow to total precipitation.
- ECMWF IFS 0.25° and GFS Seamless are requested via [Open-Meteo](https://open-meteo.com/en/docs). 取两模型较高风险，温度取包络。灰色表示缺数据，退出码 1，单独复查。Use the higher grade and outer temperature range. Grey means unavailable. Retry affected sites only.
- drops 为同模型前 1、2、3 日最低温减当日最低温，正数表示降温，含过去三天模式数据。Daily lows are proxies for 24/48/72 h changes, not rolling observations. anomaly = model daily mean minus [ERA5](https://open-meteo.com/en/docs/historical-weather-api) 1991–2020 same calendar day mean. 闰日取相邻日均值。首次按点下载历史日均温，仅缓存常年值于 ~/.cache/china-weather-risk-brief/。
- 以下是内部筛查阈值，每列任一项触发，红优先。These are planning thresholds. Any trigger wins, red first. Green means no trigger. Neither a cold-wave declaration nor a safety clearance.

|因素 / Factor|黄 / Review|红 / Urgent review|
|---|---|---|
|最低温 / Low °C|≤0|≤−15|
|降温 / Drop °C, 1/2/3 days|≥4/6/8|≥8/10/12|
|降水 / Precipitation mm|≥10|≥50|
|降雪 / Snow cm|>0|≥5|
|阵风 / Gust km/h|≥40|≥75|
|湿滑 / Wet surface possible|低温 ≤1°C 且降水 >0 mm|—|

核对 [Windy](https://www.windy.com/) · [Ventusky](https://www.ventusky.com/) · [彩云天气](https://caiyunapp.com/) · [中国天气网](https://www.weather.com.cn/)。Cross-check official local warnings and transport notices before acting.

[免费接口限非商业用途 / Hosted free tier is non-commercial](https://open-meteo.com/en/pricing). 商用请先取得相应预报、历史及地理编码权限，通过私有环境变量 OPEN_METEO_KEY 使用客户接口。Commercial users need licensed access. Network availability and quotas vary. Data via Open-Meteo, ECMWF, NOAA and Copernicus ERA5, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived grades and anomalies are local calculations.

[实测 / Sample](sample.md) · [JSON](sample.json) · [PNG](example.png)
