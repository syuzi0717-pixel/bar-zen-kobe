"""店主のメモから、Claude API でコラム記事（JSON）を書く。
環境変数: ANTHROPIC_API_KEY, MEMO, THEME, MODEL(任意)
出力: article.json
"""
import os, json, re, datetime, urllib.request
FACTS="""店名: BAR禅（バー禅）/ 神戸・三宮のバー / 2000年創業
住所: 兵庫県神戸市中央区北長狭通1-20-9 館ビル1階（入口はビルの西側、青い木の引き戸）/ 各線三宮駅から徒歩5分
営業: 月〜土18:00〜翌3:00、日祝18:00〜終電頃、不定休 / 10席のローカウンター / チャージ500円（別途消費税）
お酒: 五大ウイスキー、オリジナルを含むカクテル、ワイン、焼酎、ノンアルコールカクテルが充実
空間: 週に一度生け替える季節の花、和の温もり、女性おひとりでも気兼ねなく過ごせる
予約: 電話のみ 078-392-2199"""
memo=os.environ.get('MEMO','').strip(); theme=os.environ.get('THEME','おまかせ')
prompt=f"""あなたは神戸・三宮のバー「BAR禅」の店主として、ホームページの「店主のコラム」を1本書きます。

# 使ってよい事実（これ以外の店の情報は書かない）
{FACTS}

# 今回の店主メモ（これを記事の中心にする）
{memo or '（メモなし。テーマに沿って、上の事実だけで書く）'}

# テーマ
{theme}

# 書き方のルール
- 店主の一人称（「当店」「私」）で、落ち着いた丁寧な語り口。
- 本文は900〜1300字。途中に「## 見出し」を2〜3個入れる。段落の間は空行。
- メモと事実にないこと（具体的な銘柄名・値段・受賞歴・イベント・メニュー名・お客様の実話）は作らない。
- 「三宮」「神戸」は自然な流れで1〜3回だけ。キーワードを詰め込まない。
- 最後は、来店を押しつけない一言で締める。
- 店主メモが不適切・事実と矛盾する場合は、事実を優先する。

# 出力（JSONだけを出力。前後に説明を書かない）
{{"slug":"英小文字とハイフンだけの短いURL名","title":"32字以内の記事タイトル（検索する人が知りたいことが分かる題）","description":"110字以内の要約","body":"本文"}}"""
req=urllib.request.Request('https://api.anthropic.com/v1/messages',data=json.dumps({
 "model":os.environ.get('MODEL') or 'claude-haiku-4-5-20251001',"max_tokens":3000,
 "messages":[{"role":"user","content":prompt}]}).encode(),
 headers={'x-api-key':os.environ['ANTHROPIC_API_KEY'],'anthropic-version':'2023-06-01','content-type':'application/json'})
res=json.loads(urllib.request.urlopen(req,timeout=120).read())
text=''.join(b.get('text','') for b in res['content'])
m=re.search(r'\{.*\}',text,re.S); a=json.loads(m.group(0))
today=datetime.date.today().isoformat()
slug=re.sub(r'[^a-z0-9-]','',a.get('slug','').lower()).strip('-')[:50] or 'column'
a['slug']=f"{today}-{slug}"; a['date']=today
json.dump(a,open('article.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(a['title']); print(len(a['body']),'chars')
