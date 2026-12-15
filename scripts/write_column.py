"""店主のメモから、Claude API でコラム記事（JSON）を書く。
環境変数: ANTHROPIC_API_KEY, MEMO, THEME, MODEL(任意)
出力: article.json
"""
import os, json, re, datetime, urllib.request, urllib.error
FACTS="""店名: BAR禅（バー禅）/ 神戸・三宮のバー / 2000年創業
住所: 兵庫県神戸市中央区北長狭通1-20-9 館ビル1階（入口はビルの西側、青い木の引き戸）/ 各線三宮駅から徒歩5分
営業: 月〜土18:00〜翌3:00、日祝18:00〜終電頃、不定休 / 10席のローカウンター / チャージ500円（別途消費税）
お酒: 五大ウイスキー、オリジナルを含むカクテル、ワイン、焼酎、ノンアルコールカクテルが充実
空間: 週に一度生け替える季節の花、和の温もり、女性おひとりでも気兼ねなく過ごせる
予約: 電話のみ 078-392-2199"""
memo=os.environ.get('MEMO','').strip(); theme=os.environ.get('THEME','おまかせ')
prompt=f"""あなたは神戸・三宮のバー「BAR禅」の店主として、ホームページの「店主のコラム」を1本書きます。

# 店の事実（これ以外の店の情報は書かない。本文で全部を紹介する必要はない）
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
- 店の紹介（創業年・席数・花・お酒の品ぞろえ・場所・入口・営業時間・予約方法など）を本文にまとめて書かない。記事の下に店の情報の欄が自動で付くので、くり返すとしつこくなる。
- 上の事実は、テーマに直接関係するときだけ、ひと言さりげなく触れる程度にする（記事全体で1〜2か所まで）。
- 記事はテーマの話そのもの（楽しみ方・季節・店主の考え）で読みごたえを出す。
- 最後は、来店を押しつけない一言で締める。
- 店主メモが不適切・事実と矛盾する場合は、事実を優先する。

# 出力
書き上げた記事は、必ず save_column ツールに入れて提出する。"""
TOOL={"name":"save_column","description":"書き上げたコラム記事を保存する",
 "input_schema":{"type":"object","properties":{
  "slug":{"type":"string","description":"英小文字とハイフンだけの短いURL名"},
  "title":{"type":"string","description":"32字以内の記事タイトル（検索する人が知りたいことが分かる題）"},
  "description":{"type":"string","description":"110字以内の要約"},
  "body":{"type":"string","description":"本文（900〜1300字、## 見出しを2〜3個、段落の間は空行）"}},
  "required":["slug","title","description","body"]}}

def ask():
    req=urllib.request.Request('https://api.anthropic.com/v1/messages',data=json.dumps({
     "model":os.environ.get('MODEL') or 'claude-haiku-5-5',"max_tokens":6000,
     "tools":[TOOL],"tool_choice":{"type":"tool","name":"save_column"},
     "messages":[{"role":"user","content":prompt}]}).encode(),
     headers={'x-api-key':os.environ['ANTHROPIC_API_KEY'],'anthropic-version':'2023-06-01','content-type':'application/json'})
    try:
        res=json.loads(urllib.request.urlopen(req,timeout=180).read())
    except urllib.error.HTTPError as e:
        print('APIエラー:',e.code,e.read().decode('utf-8','replace')[:1000]); return None
    for b in res.get('content',[]):
        if b.get('type')=='tool_use':
            a=b.get('input',{})
            if all(isinstance(a.get(k),str) and a[k].strip() for k in ('title','description','body')) and len(a['body'])>=400:
                return a
    print('うまく書けなかった応答:',res.get('stop_reason'),json.dumps(res.get('content'),ensure_ascii=False)[:1500])
    return None

a=None
for i in range(3):
    a=ask()
    if a: break
    print(f'{i+1}回目は失敗。もう一度書かせます。')
if not a: raise SystemExit('記事を書けませんでした（上のメッセージを確認）')
today=datetime.date.today().isoformat()
slug=re.sub(r'[^a-z0-9-]','',a.get('slug','').lower()).strip('-')[:50] or 'column'
a['slug']=f"{today}-{slug}"; a['date']=today
json.dump(a,open('article.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(a['title']); print(len(a['body']),'chars')
