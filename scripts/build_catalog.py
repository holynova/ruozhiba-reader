#!/usr/bin/env python3
"""Merge explicitly licensed candidate datasets and attach annual archive references.
Input files are kept outside the released project. Never scrape Tieba.
"""
from pathlib import Path
import argparse, collections, csv, difflib, hashlib, json, re, unicodedata
from urllib.parse import quote
ap=argparse.ArgumentParser()
ap.add_argument('--audit-dir',type=Path,required=True)
ap.add_argument('--better',type=Path,required=True)
ap.add_argument('--extra',type=Path,action='append',default=[])
ap.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1]/'data'/'entries.json')
args=ap.parse_args()
A=args.audit_dir
normalize=lambda x: unicodedata.normalize('NFKC',str(x)).strip()
def compact(s):
 return ''.join(c for c in normalize(s).lower() if c.isalnum())
def clean(s):
 return re.sub(r'\s+',' ',normalize(s)).strip()
def annual_text(x):
 return re.sub(r'^\s*\d{1,3}\s*[、.．:：)）]?\s*','',clean(x))
def src(n,u):return {'name':n,'url':u}
better_commit='1a9e0d35bc95b32fd432563f3c62a44f486de3a4'
mit_commit='928fd2220f115a250a9bf91330568d7c6d6ba23f'
ley_commit='0c801f85a4506dcfdb9afced4ceaa5ab2757987d'
dx_commit='e8b662df69274f984d06d05063da57b1e94c4fa4'
year_urls={2018:'5987062088',2019:'6394421381',2020:'7339397421',2021:'7708339765',2022:'8202002333',2023:'8807455743',2024:'9354404050',2025:'10354221105'}
flags=collections.Counter()
# Conservative broad hygiene filter; does not claim professional review of every joke.
# Drop explicit sexual content, targeted abuse/slurs, self-harm/physical harm instructions,
# toxic substances, identifying contacts or long strings of digits, troll promotions.
blocked=re.compile(r'裸奔|鲨了自己|鲨自己|鲨了别人|约架|虐待|偷拍|冻死|烧死|捅死|砍死|扔下楼|抛尸|死者家属|强奸|轮奸|奸尸|猥亵|乱伦|约炮|卖淫|嫖娼|裸聊|黄片|色情|自慰|手淫|性交|阴茎|阴道|龟头|精液|高潮|肛交|口交|鸡巴|几把|傻逼|傻[叉屌]|婊子|操你|艹你|妈的|你妈|死全家|黑鬼|支那|畜生|纳粹|种族清洗|自杀|跳楼|割腕|上吊|安乐死|毒死|杀人|杀死|杀掉|分尸|肢解|枪击|爆炸物|炸弹|恐怖袭击|制造.*武器|樟脑丸|百草枯|老鼠药|氰化|毒品|吸毒|裸[照体]|私处|强暴|进重症|器官.*买卖|未成年.*性|微信号|手机号|身份证号|QQ号|加群|抽奖|广告|https?://|\b\d{8,}\b',re.I)
def eligible(t):
 if not(6<=len(t)<=105) or len(compact(t))<5:return 'length'
 if blocked.search(t):return 'editorial_filter'
 return None
def cat(t):
 if re.search('钱|工资|银行|账|买|卖|元钱|价格|贷款|股票|利息',t):return '金钱与生活'
 if re.search('数学|数字|厘米|米长|概率|等于|无穷|算|除以|乘以|加减|平方',t):return '数字与逻辑'
 if re.search('月亮|太阳|地球|宇宙|物理|重力|光速|磁|电|温度|时间|速度|空气|氧气|真空',t):return '自然与科学'
 if re.search('动物|猴|猫|狗|鱼|猪|牛|鸡|鸭|羊|蚂蚁|昆虫|鸟|植物|树|花',t):return '动物与自然'
 if re.search('爸爸|妈妈|父母|儿子|女儿|家人|爷爷|奶奶|老婆|丈夫|孩子|朋友|同学',t):return '人间日常'
 if re.search('字|词|成语|名字|称呼|读音|英语|汉语|中文|汉字|语言|谐音',t):return '语言游戏'
 if re.search('古代|皇帝|皇上|历史|秦始皇|孙悟空|三国|诸葛|孔子',t):return '历史与想象'
 return '一本正经'
annual=collections.defaultdict(list)
archive_counts={}
for p in sorted(A.glob('*.tsv')):
 if not re.match(r'^20\d\d',p.stem):continue
 year=int(p.stem[:4])
 if year not in year_urls:continue
 rows=list(csv.reader(p.open(encoding='utf-8-sig'),delimiter='\t'))
 n=0
 for row in rows[1:]:
  if len(row)<3 or not row[2].strip():continue
  text=annual_text(row[2]);k=compact(text)
  if not k:continue
  n+=1;annual[k].append(src(f'{year} 年度佳帖（索引匹配）',f'https://tieba.baidu.com/p/{year_urls[year]}'))
 archive_counts[p.stem]=n
# Also read first aggregator only for original thread links.
good=collections.defaultdict(list)
raw_links=collections.defaultdict(list)
for r in json.load((A/'good.json').open()):
 k=compact(r.get('title','')); href=r.get('href')
 if k and isinstance(href,str) and re.match(r'^/p/\d+',href):
  good[k].append(src('贴吧·吧主推荐原帖（档案匹配）','https://tieba.baidu.com'+href.split('?')[0]))
# Collect and exact merge. Source provenance is preserved on each surviving text.
records={}; raw=collections.Counter(); unique=collections.Counter(); records_sources=collections.Counter()
def add(t,s,source,mark=None):
 raw[source]+=1
 t=clean(t)
 reason=eligible(t)
 if reason: flags[reason]+=1;return
 if mark:flags['source_flag']+=1;return
 k=compact(t)
 if k in records:
  flags['exact_duplicates']+=1
  if s not in records[k]['sources']:records[k]['sources'].append(s)
  records[k]['dataset_names'].add(source)
 else:
  records[k]={'text':t,'sources':[s],'dataset_names':{source}};unique[source]+=1
for i,r in enumerate(json.load(args.better.open()),1):
 add(r['instruction'],src('Better-Ruozhiba · Apache-2.0',f'https://github.com/FunnySaltyFish/Better-Ruozhiba/blob/{better_commit}/ruozhiba_qa.json#L{2+4*(i-1)+1}'),'Better-Ruozhiba')
for p in sorted((A/'llmqa-tar/questions').glob('ruozhiba-*.json')):
 r=json.load(p.open())
 add(r['question'],src('LLM-Ruozhiba-QA · MIT',f'https://github.com/hzwer/LLM-Ruozhiba-QA/blob/{mit_commit}/questions/{p.name}'),'LLM-Ruozhiba-QA',r.get('is_too_weird') is True or r.get('is_sexual') is True)
for f in args.extra:
 for r in json.load(f.open()):
  name=r['sourceName']
  short={'HFL ruozhiba_gpt4':'HFL · Apache-2.0','kirp ruozhiba-raw (high engagement titles)':'kirp · Apache-2.0'}.get(name,name+' · '+r['sourceLicense'])
  add(r['text'],src(short,r['sourceUrl']),name)
  k=compact(r['text']); url=r.get('originalUrl','')
  if k in records and isinstance(url,str) and re.fullmatch(r'https://tieba.baidu.com/p/\d+',url):
   raw_links[k].append(src('贴吧·原帖（历史档案）',url))
# Conservative near duplicates: high similarity and shared character trigram.
# Keep deterministic first item, merge provenance with variants explicitly marked.
idx=collections.defaultdict(set); kept={}
for k,v in records.items():
 grams={k[i:i+3] for i in range(max(0,len(k)-2))}
 cand=set().union(*(idx[g] for g in grams)) if grams else set()
 match=None
 if len(k)>=12:
  for j in sorted(cand,key=lambda j:(-len(grams & {j[i:i+3] for i in range(len(j)-2)}),j)):
   if abs(len(j)-len(k))>max(2,round(len(k)*.09)):continue
   if difflib.SequenceMatcher(None,j,k,autojunk=False).ratio()>=.94:match=j;break
 if match:
  flags['near_duplicates']+=1
  kept[match]['dataset_names'].update(v['dataset_names'])
  for s in v['sources']:
   if s not in kept[match]['sources']:kept[match]['sources'].append({'name':s['name']+'（近似异文）','url':s['url']})
 else:
  kept[k]=v
  for g in grams:idx[g].add(k)
out=[];matched=collections.Counter()
for k,v in kept.items():
 # Prefer directly linked archival provenance before dataset file links.
 sources=list(dict.fromkeys((s['name'],s['url']) for s in raw_links.get(k,[])+good.get(k,[])+annual.get(k,[])+v['sources']))
 if k in good:matched['推荐帖']+=1
 if k in raw_links:matched['有互动数据的原帖']+=1
 if k in annual:matched['年度佳帖']+=1
 for ds in v['dataset_names']:records_sources[ds]+=1
 out.append({'id':'q-'+hashlib.sha256(k.encode()).hexdigest()[:14],'text':v['text'],'kind':'original','sources':[{'name':n,'url':u} for n,u in sources],'category':cat(v['text'])})
# The archives below are not licensed for full-text replication. Add links only, grouped by year.
for year,url_id in year_urls.items():
 out.append({'id':f'archive-{year}','text':f'{year} 年弱智吧年度佳帖：打开原年度盘点，浏览该年的完整来源。','kind':'reference','category':'年度佳帖','sources':[src('百度贴吧·年度盘点',f'https://tieba.baidu.com/p/{url_id}'),src('dataxiv 整理索引',f'https://github.com/dataxiv/data-ruozhiba/tree/{dx_commit}/弱智吧年度佳贴tsv')]})
for id_,text_,sources_ in [
 ('archive-top100','2025 年弱智吧二十一周年：出圈段子百条盘点原帖。',[src('贴吧·周年盘点','https://tieba.baidu.com/p/10130417881')]),
 ('archive-ley','历史汇编：年度佳帖、吧主推荐与普通帖标题。',[src('Leymore/ruozhiba',f'https://github.com/Leymore/ruozhiba/tree/{ley_commit}')]),
 ('archive-tencent','腾讯文档整理集：年度盘点与疑问句汇总。',[src('腾讯文档','https://docs.qq.com/sheet/DUlZ6aURhamdwb1RO')]),
 ('archive-hf-raw','Hugging Face 论坛历史数据档案：包含原帖位置与互动统计。',[src('kirp/ruozhiba-raw','https://huggingface.co/datasets/kirp/ruozhiba-raw')]),
 ('archive-hf-qa','Hugging Face 精选问答数据：原项目与 GPT-4 回答。',[src('LooksJuicy/ruozhiba','https://huggingface.co/datasets/LooksJuicy/ruozhiba')]),
 ('archive-research','COIG-CQIA 研究数据：筛选问题与回答；不在本册逐条转载未明授权内容。',[src('COIG-CQIA','https://huggingface.co/datasets/m-a-p/COIG-CQIA/tree/main/ruozhiba')]),
 ('archive-hfl','Hugging Face GPT-4 数据：两个回答版本共用一组问题。',[src('hfl/ruozhiba_gpt4','https://huggingface.co/datasets/hfl/ruozhiba_gpt4')]),
 ('archive-analysis','双关与笑点分析的小型数据集：可以浏览原分析来源。',[src('hugfaceguy0001/retarded_bar','https://huggingface.co/datasets/hugfaceguy0001/retarded_bar')])]:
 out.append({'id':id_,'text':text_,'kind':'reference','sources':sources_,'category':'来源索引'})
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
stats={'candidate_rows':dict(raw),'filtered_or_merged':dict(flags),'retained_with_dataset_provenance':dict(records_sources),'quoted_entries':len(kept),'reference_entries':len(out)-len(kept),'matched_archive':dict(matched),'annual_archive_rows':archive_counts,'archive_recommended_titles':sum(len(v) for v in good.values()),'categories':dict(collections.Counter(v['category'] for v in out))}
(args.out.parent/'stats.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(stats,ensure_ascii=False,indent=2))
