import json,os
from qa import QA
from runtxt import RUN, TO
W=os.path.expanduser('~/outbox/chart/_work/2026-12-13.json')
os.makedirs(os.path.dirname(W),exist_ok=True)
mr=json.load(open(os.path.expanduser('~/chart-of-the-day/data/_macro_release.json')))
charts=[json.load(open(f'parts/{i}.json')) for i in range(1,6)]
doc={"date":"2026-12-13","weekday":"星期日",
"headline":"Fed 升息後 VIX 跳回 26，銀行陷熊市、高收益逼近前高",
"standfirst":"升息隔天 VIX 跳 5.5 點、近三年第 10 大；銀行股跌入熊市，金融 ETF 自高點跌幅與標普同為 8%。第四季 30 年期美債反降 34 基點，中國大型股 ETF 收 20 個月新低，高收益利差一週擴 21 基點。",
"window":{"from":"2026-12-13T11:32:05+08:00","to":TO},
"charts":charts,
"about":{"upstream":["advisory-rewrite/data/2026-12-13.json"],"data_path":"prefetch","renderer_version":"chartkit 2026-08-20","macro_release":mr,"run":RUN,"qa_dispositions":QA}}
json.dump(doc,open(W,'w'),ensure_ascii=False,indent=1)
print(len(open(W).read()))
