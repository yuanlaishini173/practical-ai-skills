# 中国出行与施工气象研判 · 2026-12-18 验收快照

时间均为北京时间。以下是当时的预报，未用事后实况验证预报准确率。

## 实测

- 09:07:10 执行 `python3 scripts/weather_brief.py 北京 南京 哈尔滨 广州 --out sample`。见[完整日报和七日矩阵](sample.md)、[全部数值](sample.json)、[1920×1080 卡片](example.png)。逐项核对 4 城 × 7 天 × 2 模型，56 组均含六项气象量、三个降幅和距平。检查分级取高与距平计算，28 个城市日中红 6、黄 15、绿 7。已检查缩略图中文字和边界。
- 09:09:02 执行 `python3 scripts/weather_brief.py --trip 北京 32.06,118.8 --date 2026-12-19 --out trip`。见[出行卡](trip.md)、[详细 JSON](trip.json)。北京和南京均黄，南京有雨雪及湿滑风险。
- 首日哈尔滨 GFS 日均温 −13.2°C，较 ERA5 同期高 3.0°C，日最低温仍达 −15.9°C。同期偏暖仍要防冻。南京首日两模型预报雪量为 2.17 和 1.40 cm。
- 技能结构校验通过。实测为本机免费接口，未测试企业付费端点、所有地区的网络可用性或各客户端加载。企业商业调用需[相应授权](https://open-meteo.com/en/pricing)。

## 发布快照 · 09:10:12

[GitHub 主提交](https://github.com/yuanlaishini173/practical-ai-skills/commit/337fcf752292e0232bf7c1a52387163fa119c43c) 已回读并核对完整目录树。本机 Git HTTPS 无推送凭证，使用 GitHub 连接器提交。仅更新指定公开仓库。

X @buyitianzi 的原 Pixel Buffer 队列已读取本条，排第 6。主帖附 example.png，首条自评为 [SKILL.md](https://github.com/yuanlaishini173/practical-ai-skills/blob/main/skills/china-weather-risk-brief/SKILL.md)。已核对防重复、主帖无外链、图文哈希及内容扫描。原消费者启用，沿用 25–65 分钟随机间隔。当时全频道冷却至 09:44:09，具体发布时间待定。尚无主帖、回复公开回执。

> Harbin can be 3°C warmer than normal and still hit −15.9°C.<br>
> Packing for China? Check the low AND the anomaly.<br>
> Compare ECMWF + GFS for 7 days across your route.<br>
> 四城实测｜出行看雨雪，工地查防冻。

- PNG SHA-256 `5d7b733e304173d701d911d8c76b991a7c2f37414b82375e519075f8c13117d1`
- 入队批次 SHA-256 `db56cd2f35fc8cc08911a462aa3cbfb87ed8e1649bc9cb0df48f72dd776980de`
