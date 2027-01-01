#!/usr/bin/env python3
"""
流星のロックマン（初代） エリア別マップ攻略ページ・SVGワールド図 ジェネレータ

使い方（リポジトリルートから実行）:
    python3 scripts/generate-maps.py

処理内容:
    content/docs/ 配下の既存データベース（ウイルス・ボスキャラ・ライブラリ・
    HPメモリ・ウォーロックの武器・ショップ・カードトレーダー・トランサーイベント）を
    エリア別に逆引き集計し、以下を自動生成・更新します。
      - content/docs/マップ/_index.md（ワールドガイド SVG 図＋地域ナビ）
      - content/docs/マップ/<地域名>/_index.md（地域別エリア逆引き攻略）
"""

import os
import re
import html
import unicodedata
from collections import defaultdict

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "content", "docs")

def norm(s):
    s = unicodedata.normalize("NFKC", s)
    return s.replace("　", " ").strip()

def strip_md_links(s):
    s = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', s)
    s = re.sub(r'\(\(([^)]+)\)\)', r'（\1）', s)
    return s

def hugo_anchor(text):
    t = text.strip().lower()
    t = re.sub(r'[・（）()「」『』！!？?：:～〜/／、。,.]', '', t)
    t = re.sub(r'\s+', '-', t)
    return t

REGIONS = [
    {
        "slug": "コダマタウン",
        "title": "コダマタウン",
        "seoTitle": "【流星のロックマン1】コダマタウン・展望台・トラックの電脳のマップ攻略｜CHIPCOM",
        "desc": "『流星のロックマン（初代）』コダマタウン、スバルの家、BIGWAVE、てんぼうだい、トラックの電脳1・2等のエリア別出現ボス・ウイルス・HPメモリ・ショップ・トランサーイベント逆引きまとめ。",
        "weight": 10,
        "summary": "スバルの家・BIGWAVE・てんぼうだい・トラックの電脳など序盤の拠点。オックス・ハープのEX/SPボスやトレードマン3を収録。",
        "areas": [
            "コダマタウンの電波",
            "スバルのリビングの電波",
            "スバルのへやの電波",
            "いいんちょうのへやの電波",
            "ゴン太のへやの電波",
            "キザマロのへやの電波",
            "BIGWAVEの電波",
            "てんぼうだいの電波",
            "カンバンの電波",
            "ピッチングマシンの電脳",
            "ビデオデッキの電脳",
            "ピアノの電脳",
            "ゲームの電脳",
            "トラックの電脳1",
            "トラックの電脳2",
        ],
    },
    {
        "slug": "アマケン",
        "title": "アマケン",
        "seoTitle": "【流星のロックマン1】アマケン・科学館・ぎじうちゅうの電脳のマップ攻略｜CHIPCOM",
        "desc": "『流星のロックマン（初代）』アマケンがいかん・げんかん・かがくかん・けんきゅう室・ぎじうちゅうの電脳1〜3等の出現ボス（キグナス・キャンサー）、ウイルス、HPメモリ、ショップ逆引きまとめ。",
        "weight": 20,
        "summary": "アマケンがいかん・げんかん・かがくかん・けんきゅう室・ぎじうちゅう。キグナス・キャンサーの出現場所やショップを収録。",
        "areas": [
            "アマケンがいかんの電波",
            "アマケンげんかんの電波",
            "かがくかんの電波",
            "ぎじうちゅうの電波",
            "けんきゅう室の電波",
            "ぎじうちゅうの電脳1",
            "ぎじうちゅうの電脳2",
            "ぎじうちゅうの電脳3",
            "ロケットの電脳",
            "うちゅうふくの電脳",
            "じっけんモニターの電脳",
        ],
    },
    {
        "slug": "コダマ小学校",
        "title": "コダマ小学校",
        "seoTitle": "【流星のロックマン1】コダマ小学校・学校の電脳1〜3のマップ攻略｜CHIPCOM",
        "desc": "『流星のロックマン（初代）』コダマ小学校（しょうめんげんかん・たいいくかん・各教室・ほうそう室・学校の電脳1〜3）の出現ボス（リブラ）、ウイルス、HPメモリ、トランサーイベント逆引きまとめ。",
        "weight": 30,
        "summary": "しょうめんげんかん・たいいくかん・各教室・学校の電脳1〜3。リブラ・バランスEX/SPやサブカードショップ、武器入手先を収録。",
        "areas": [
            "しょうめんげんかんの電波",
            "1Fろうかの電波",
            "2Fろうかの電波",
            "たいいくかんの電波",
            "1-A教室の電波",
            "1-B教室の電波",
            "5-A教室の電波",
            "5-B教室の電波",
            "ほうそう室の電波",
            "こうちょうぞうの電脳",
            "学校の電脳1",
            "学校の電脳2",
            "学校の電脳3",
        ],
    },
    {
        "slug": "ヤシブタウン-103デパート",
        "title": "ヤシブタウン・103デパート",
        "seoTitle": "【流星のロックマン1】ヤシブタウン・103デパート・アナコンダロボの電脳攻略｜CHIPCOM",
        "desc": "『流星のロックマン（初代）』ヤシブタウン、103デパート1F・イベントかいじょう・おくじょう、アナコンダロボの電脳1〜3の出現ボス（オヒュカス・ウルフ）、ウイルス、HPメモリ逆引きまとめ。",
        "weight": 40,
        "summary": "ヤシブタウン・103デパート・イベントかいじょう・アナコンダロボの電脳。オヒュカス・ウルフのEX/SPやトレードマン5を収録。",
        "areas": [
            "ヤシブタウンの電波",
            "103デパート1Fの電波",
            "イベントかいじょうの電波",
            "103デパートおくじょうの電波",
            "1Fスピーカーの電脳",
            "ようふくやの電脳",
            "けしょうだいの電脳",
            "クレープやの電脳",
            "アナコンダロボの電脳1",
            "アナコンダロボの電脳2",
            "アナコンダロボの電脳3",
        ],
    },
    {
        "slug": "ドリームアイランド",
        "title": "ドリームアイランド",
        "seoTitle": "【流星のロックマン1】ドリームアイランド・はいきぶつの電脳のマップ攻略｜CHIPCOM",
        "desc": "『流星のロックマン（初代）』ドリームアイランド、ドリームこうえん、ゴミしゅうせきじょ、はいきぶつの電脳1〜3、アイランドちかの出現ボス（ジェミニ・クラウン）、ウイルス、ショップ逆引きまとめ。",
        "weight": 50,
        "summary": "ドリームこうえん・ゴミしゅうせきじょ・はいきぶつの電脳・アイランドちか。ジェミニ・クラウンや電波商人・トレードマンSPを収録。",
        "areas": [
            "ドリームアイランドの電波",
            "ドリームこうえんの電波",
            "ゴミしゅうせきじょの電波",
            "ゴミしょりじょうの電脳",
            "リサイクルひんの電脳",
            "ぶらさがりきの電脳",
            "とうだいの電脳",
            "はいきぶつの電脳1",
            "はいきぶつの電脳2",
            "はいきぶつの電脳3",
            "ドリームアイランドちかの電波",
        ],
    },
    {
        "slug": "宇宙ステーション",
        "title": "宇宙ステーション",
        "seoTitle": "【流星のロックマン1】宇宙ステーション・ステーションの電脳1〜4のマップ攻略｜CHIPCOM",
        "desc": "『流星のロックマン（初代）』終盤ダンジョン（サービス・くうちょう・はつでん・きょじゅうモジュール、ステーションの電脳1〜4）の出現ウイルス、HPメモリ、入手カード逆引きまとめ。",
        "weight": 60,
        "summary": "第7話ラストダンジョン。各モジュールの電波とステーションの電脳1〜4（上位ウイルス・レアカード多数）を収録。",
        "areas": [
            "サービスモジュールの電波",
            "くうちょうモジュールの電波",
            "はつでんモジュールの電波",
            "きょじゅうモジュールの電波",
            "ステーションの電脳1",
            "ステーションの電脳2",
            "ステーションの電脳3",
            "ステーションの電脳4",
        ],
    },
    {
        "slug": "うちゅうくうかんの電波",
        "title": "うちゅうくうかんの電波",
        "seoTitle": "【流星のロックマン1】うちゅうくうかんの電波1〜3のマップ攻略（クリア後・サテライト管理者）｜CHIPCOM",
        "desc": "『流星のロックマン（初代）』クリア後エリア「うちゅうくうかんの電波1〜3」の出現ボス（ペガサス・レオ・ドラゴン）、電波商人（ギガカード販売）、出現ウイルス、入手アイテム逆引きまとめ。",
        "weight": 70,
        "summary": "クリア後エリア（第8話）。うちゅうくうかんの電波2のギガ販売ショップや、電波3最奥のサテライト管理者を収録。",
        "areas": [
            "うちゅうくうかんの電波1",
            "うちゅうくうかんの電波2",
            "うちゅうくうかんの電波3",
        ],
    },
]

ALIASES = {
    "うちゅうくうかんの電波1": ["うちゅうくうかんの電波1", "宇宙空間の電波1"],
    "うちゅうくうかんの電波2": ["うちゅうくうかんの電波2", "宇宙空間の電波2"],
    "うちゅうくうかんの電波3": ["うちゅうくうかんの電波3", "宇宙空間の電波3"],
    "ステーションの電脳1": ["ステーションの電脳1"],
    "ステーションの電脳2": ["ステーションの電脳2"],
    "ステーションの電脳3": ["ステーションの電脳3"],
    "ステーションの電脳4": ["ステーションの電脳4"],
    "サービスモジュールの電波": ["サービスモジュール"],
    "くうちょうモジュールの電波": ["くうちょうモジュール"],
    "はつでんモジュールの電波": ["はつでんモジュール"],
    "きょじゅうモジュールの電波": ["きょじゅうモジュール"],
    "ドリームアイランドちかの電波": ["ドリームアイランドちか", "アイランドちか"],
    "ドリームこうえんの電波": ["ドリームこうえん"],
    "ゴミしゅうせきじょの電波": ["ゴミしゅうせきじょ", "ごみしゅうせきじょ"],
    "ゴミしょりじょうの電脳": ["ゴミしょりじょう"],
    "リサイクルひんの電脳": ["リサイクルひん"],
    "ぶらさがりきの電脳": ["ぶらさがりき"],
    "とうだいの電脳": ["とうだいの電脳"],
    "はいきぶつの電脳1": ["はいきぶつの電脳1", "廃棄物の電脳1"],
    "はいきぶつの電脳2": ["はいきぶつの電脳2", "廃棄物の電脳2"],
    "はいきぶつの電脳3": ["はいきぶつの電脳3", "廃棄物の電脳3"],
    "ドリームアイランドの電波": ["ドリームアイランド"],
    "アナコンダロボの電脳1": ["アナコンダロボの電脳1"],
    "アナコンダロボの電脳2": ["アナコンダロボの電脳2"],
    "アナコンダロボの電脳3": ["アナコンダロボの電脳3"],
    "103デパートおくじょうの電波": ["103デパートおくじょう"],
    "103デパート1Fの電波": ["103デパート1F"],
    "イベントかいじょうの電波": ["イベントかいじょう"],
    "1Fスピーカーの電脳": ["1Fスピーカー"],
    "ようふくやの電脳": ["ようふくや"],
    "けしょうだいの電脳": ["けしょうだい"],
    "クレープやの電脳": ["クレープや"],
    "ヤシブタウンの電波": ["ヤシブタウン"],
    "学校の電脳1": ["学校の電脳1"],
    "学校の電脳2": ["学校の電脳2"],
    "学校の電脳3": ["学校の電脳3"],
    "しょうめんげんかんの電波": ["しょうめんげんかん"],
    "1Fろうかの電波": ["1Fろうか"],
    "2Fろうかの電波": ["2Fろうか"],
    "たいいくかんの電波": ["たいいくかん"],
    "1-A教室の電波": ["1-A教室", "1-Aの電脳"],
    "1-B教室の電波": ["1-B教室", "1-Bの電脳"],
    "5-A教室の電波": ["5-A教室", "5-Aの電脳"],
    "5-B教室の電波": ["5-B教室", "5-Bの電脳"],
    "ほうそう室の電波": ["ほうそう室"],
    "こうちょうぞうの電脳": ["こうちょうぞう"],
    "ぎじうちゅうの電脳1": ["ぎじうちゅうの電脳1"],
    "ぎじうちゅうの電脳2": ["ぎじうちゅうの電脳2"],
    "ぎじうちゅうの電脳3": ["ぎじうちゅうの電脳3"],
    "アマケンがいかんの電波": ["アマケンがいかん"],
    "アマケンげんかんの電波": ["アマケンげんかん"],
    "かがくかんの電波": ["かがくかん"],
    "ぎじうちゅうの電波": ["ぎじうちゅう"],
    "けんきゅう室の電波": ["けんきゅう室"],
    "ロケットの電脳": ["ロケットの電脳"],
    "うちゅうふくの電脳": ["うちゅうふくの電脳"],
    "じっけんモニターの電脳": ["じっけんモニター"],
    "トラックの電脳1": ["トラックの電脳1"],
    "トラックの電脳2": ["トラックの電脳2"],
    "スバルのリビングの電波": ["スバルのリビング"],
    "スバルのへやの電波": ["スバルのへや", "スバルの部屋"],
    "いいんちょうのへやの電波": ["いいんちょうのへや", "委員長のへや"],
    "ゴン太のへやの電波": ["ゴン太のへや"],
    "キザマロのへやの電波": ["キザマロのへや"],
    "BIGWAVEの電波": ["BIGWAVE"],
    "てんぼうだいの電波": ["てんぼうだい", "展望台"],
    "カンバンの電波": ["カンバンの電波"],
    "ピッチングマシンの電脳": ["ピッチングマシン"],
    "ビデオデッキの電脳": ["ビデオデッキ"],
    "ピアノの電脳": ["ピアノの電脳"],
    "ゲームの電脳": ["ゲームの電脳"],
    "コダマタウンの電波": ["コダマタウン"],
}

RULES = []
for area, als in ALIASES.items():
    for a in als:
        RULES.append((len(a), a, area))
RULES.sort(key=lambda x: -x[0])

def match_area(text):
    t = norm(strip_md_links(text))
    for _, alias, area in RULES:
        if alias in t:
            return area
    return None

def split_table_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]

def parse_tables(md_path):
    lines = open(md_path, encoding="utf-8").read().splitlines()
    tables = []
    cur_h = ""
    i = 0
    while i < len(lines):
        if lines[i].startswith("#"):
            cur_h = strip_md_links(lines[i].lstrip("#").strip())
        if i + 1 < len(lines) and lines[i].strip().startswith("|") and re.match(r'^\s*\|[\s:-]+\|', lines[i + 1]):
            headers = split_table_row(lines[i])
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                cols = split_table_row(lines[i])
                rows.append(cols)
                i += 1
            tables.append((cur_h, headers, rows))
            continue
        i += 1
    return tables

data = defaultdict(lambda: {
    "viruses": [],
    "bosses": [],
    "cards": [],
    "hp": [],
    "weapons": [],
    "shops": [],
    "traders": [],
    "events": [],
})

# 1. ウイルス
for _, hdrs, rows in parse_tables(os.path.join(BASE, "ウイルス/_index.md")):
    if "ウイルス名" not in hdrs:
        continue
    for r in rows:
        if len(r) < 4 or not r[1]:
            continue
        vname, locs, card = r[1], r[2], strip_md_links(r[3])
        for loc in re.split(r'[・、]|<br\s*/?>', locs):
            loc = loc.strip()
            if not loc:
                continue
            a = match_area(loc)
            if a and not any(x[0] == vname for x in data[a]["viruses"]):
                data[a]["viruses"].append((vname, card))

# 2. ボスキャラ (carry forward location when cell is <br /> or empty)
for _, hdrs, rows in parse_tables(os.path.join(BASE, "ボスキャラ/_index.md")):
    if "名前" not in hdrs:
        continue
    last_loc = ""
    for r in rows:
        if len(r) < 4 or not r[1]:
            continue
        bname, loc, drop = r[1], r[2].strip(), r[3]
        if loc and loc != "<br />":
            last_loc = loc
        else:
            loc = last_loc
        a = match_area(loc)
        if a:
            data[a]["bosses"].append((bname, loc, drop))

# 3. ライブラリ (fixed/random/lock MW cards)
for _, hdrs, rows in parse_tables(os.path.join(BASE, "ライブラリ/_index.md")):
    if "カード名" not in hdrs or "入手先" not in hdrs:
        continue
    ci, si = hdrs.index("カード名"), hdrs.index("入手先")
    cur_card = ""
    for r in rows:
        if len(r) <= max(ci, si):
            continue
        if r[ci]:
            cur_card = r[ci]
        if not cur_card or not r[si]:
            continue
        for src in re.split(r'<br\s*/?>', r[si]):
            src_clean = strip_md_links(src).strip()
            if not src_clean or src_clean.startswith(("初期", "(初)", "(敵)", "(暗)", "(ト)", "暗号", "ウイルス", "トレーダー")):
                continue
            a = match_area(src_clean)
            if a and not any(x[0] == cur_card and x[1] == src_clean for x in data[a]["cards"]):
                data[a]["cards"].append((cur_card, src_clean))

# 4. HPメモリ
for sec, hdrs, rows in parse_tables(os.path.join(BASE, "HPメモリ/_index.md")):
    if "トランサーイベント" in sec:
        continue
    for r in rows:
        if len(r) < 2 or not r[0]:
            continue
        a = match_area(r[0])
        if a:
            kind = "ショップ購入" if sec == "買う" else "拾う／ミステリーウェーブ"
            data[a]["hp"].append((f"+{r[1]}（{kind}）", r[0]))

# 5. ウォーロックの武器
for _, hdrs, rows in parse_tables(os.path.join(BASE, "ウォーロックの武器/_index.md")):
    if "武器名" not in hdrs:
        continue
    for r in rows:
        if len(r) < 5 or not r[0]:
            continue
        loc_clean = strip_md_links(r[4]).strip()
        if not loc_clean or "あんごうメール" in loc_clean or "初期" in loc_clean:
            continue
        a = match_area(loc_clean)
        if a:
            data[a]["weapons"].append((r[0], f"AT:{r[1]} / RA:{r[2]} / CH:{r[3]}", loc_clean))

# 6. ショップ
for sec, hdrs, rows in parse_tables(os.path.join(BASE, "ショップ/_index.md")):
    if sec == "BIGWAVE":
        items = []
        for r in rows:
            if len(r) >= 2 and r[0]:
                items.append(f"{strip_md_links(r[0])}（{r[1]}z）" if r[1] else strip_md_links(r[0]))
        if items:
            data["BIGWAVEの電波"]["shops"].append(("BIGWAVE（ショップ）", items))
        continue
    shop_cols = [(ci, h) for ci, h in enumerate(hdrs) if h]
    for ci, shop_name in shop_cols:
        a = match_area(shop_name)
        if not a:
            continue
        items = []
        for r in rows[1:]:
            if ci + 1 < len(r) and r[ci]:
                items.append(f"{strip_md_links(r[ci])}（{r[ci+1]}z）" if r[ci+1] else strip_md_links(r[ci]))
        if items:
            label = "サブカードショップ" if "サブカード" in sec else "電波商人"
            data[a]["shops"].append((f"{shop_name}（{label}）", items))

# 7. カードトレーダー
for _, hdrs, rows in parse_tables(os.path.join(BASE, "カードトレーダー/_index.md")):
    if "名称" not in hdrs:
        continue
    for r in rows:
        if len(r) >= 4 and r[1]:
            a = match_area(r[2])
            if a:
                data[a]["traders"].append((r[1], r[2], r[3]))

# 8. トランサーイベント
for _, hdrs, rows in parse_tables(os.path.join(BASE, "トランサーイベント/_index.md")):
    if "人名" not in hdrs:
        continue
    cur_loc = ""
    for r in rows:
        if len(r) < 5 or not r[2]:
            continue
        if r[1] and r[1] != "<br />":
            cur_loc = r[1]
        a = match_area(cur_loc)
        if a:
            sol = re.sub(r'<br\s*/?>', ' ', r[3]).strip()
            rew = strip_md_links(re.sub(r'<br\s*/?>', ' ', r[4])).strip()
            data[a]["events"].append((r[2], sol, rew))

NODE_STYLES = {
    "real":   {"fill": "#ffffff", "stroke": "#0369a1", "text": "#0f172a"},
    "dung":   {"fill": "#eff6ff", "stroke": "#2563eb", "text": "#1e3a8a"},
    "hidden": {"fill": "#f5f3ff", "stroke": "#7c3aed", "text": "#4c1d95"},
}

def build_world_svg():
    nodes = [
        ("コダマタウン", 20, 120, 155, "real", "コダマタウン/"),
        ("アマケン", 230, 26, 170, "real", "アマケン/"),
        ("コダマ小学校", 230, 78, 170, "real", "コダマ小学校/"),
        ("ヤシブタウン・103デパート", 230, 130, 220, "real", "ヤシブタウン-103デパート/"),
        ("ドリームアイランド", 230, 182, 190, "real", "ドリームアイランド/"),
        ("宇宙ステーション", 495, 182, 185, "dung", "宇宙ステーション/"),
        ("うちゅうくうかんの電波", 230, 240, 210, "hidden", "うちゅうくうかんの電波/"),
    ]
    pos = {n[0]: (n[1], n[2], n[3]) for n in nodes}
    edges = [
        ("コダマタウン", "アマケン"),
        ("コダマタウン", "コダマ小学校"),
        ("コダマタウン", "ヤシブタウン・103デパート"),
        ("コダマタウン", "ドリームアイランド"),
        ("コダマタウン", "うちゅうくうかんの電波"),
        ("ドリームアイランド", "宇宙ステーション"),
    ]
    h = 34
    parts = [
        '<div class="sf-map-wrap">',
        '<svg viewBox="0 0 705 294" role="group" aria-label="流星のロックマン ワールド攻略マップ">',
    ]
    for src, dst in edges:
        x1, y1, w1 = pos[src]
        x2, y2, _ = pos[dst]
        sx, sy = x1 + w1, y1 + h / 2
        ex, ey = x2, y2 + h / 2
        mx = (sx + ex) / 2
        parts.append(f'<path d="M {sx} {sy} C {mx} {sy}, {mx} {ey}, {ex} {ey}" fill="none" stroke="#94a3b8" stroke-width="1.8" />')
    for label, x, y, w, kind, href in nodes:
        st = NODE_STYLES[kind]
        parts.append(f'<a class="sf-map-node" href="{href}">')
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="1.7" />')
        parts.append(f'<text x="{x + 12}" y="{y + 21.5}" font-size="13" font-weight="700" fill="{st["text"]}">{html.escape(label)}</text>')
        parts.append('</a>')
    parts.append('</svg>')
    parts.append(
        '<div class="sf-map-legend">'
        '<span class="sf-map-legend__item"><span class="sf-map-legend__swatch" style="background:#ffffff;border-color:#0369a1"></span>街・施設エリア</span>'
        '<span class="sf-map-legend__item"><span class="sf-map-legend__swatch" style="background:#eff6ff;border-color:#2563eb"></span>終盤ダンジョン</span>'
        '<span class="sf-map-legend__item"><span class="sf-map-legend__swatch" style="background:#f5f3ff;border-color:#7c3aed"></span>クリア後エリア</span>'
        '<span class="sf-map-legend__item">※各ボックスをクリックすると地域別逆引き攻略へ移動します。</span>'
        '</div>'
    )
    parts.append('</div>')
    return "\n".join(parts)

# Generate each region page
for reg in REGIONS:
    rdir = os.path.join(BASE, "マップ", reg["slug"])
    os.makedirs(rdir, exist_ok=True)
    areas = reg["areas"]

    lines = [
        "---",
        f'title: "{reg["title"]}"',
        f'seoTitle: "{reg["seoTitle"]}"',
        f'description: "{reg["desc"]}"',
        'date: 2027-01-01T22:00:00+09:00',
        'lastmod: 2027-01-01T22:00:00+09:00',
        f'slug: "{reg["slug"]}"',
        "draft: false",
        'tableTools: "filter"',
        f'weight: {reg["weight"]}',
        "---",
        f'# {reg["title"]}のエリア攻略',
        "",
        f'『流星のロックマン（初代）』の**{reg["title"]}**周辺について、サイト内の既存データベース（ウイルス・ボスキャラ・ライブラリ・HPメモリ・ウォーロックの武器・ショップ・カードトレーダー・トランサーイベント）をエリア別に逆引きした攻略まとめです。',
        "",
        "[← 全マップ一覧へ戻る](docs/マップ)",
        "",
        "## エリア別サマリー",
        "",
        "|エリア|出現ボス|主な入手アイテム・施設|ウイルス数|",
        "|---|---|---|---|",
    ]

    for a in areas:
        d = data[a]
        anc = hugo_anchor(a)
        boss_txt = " / ".join(b[0] for b in d["bosses"][:3]) + (" 他" if len(d["bosses"]) > 3 else "") if d["bosses"] else "—"
        bits = []
        if d["hp"]:
            bits.append(f"HPメモリ×{len(d['hp'])}")
        if d["weapons"]:
            bits.append(f"武器×{len(d['weapons'])}")
        if d["cards"]:
            bits.append(f"カード×{len(d['cards'])}")
        if d["shops"]:
            bits.append("ショップ")
        if d["traders"]:
            bits.append("トレーダー")
        if d["events"]:
            bits.append(f"依頼×{len(d['events'])}")
        item_txt = " / ".join(bits) if bits else "—"
        v_txt = f"{len(d['viruses'])}種" if d["viruses"] else "—"
        lines.append(f"|[{a}](#{anc})|{boss_txt}|{item_txt}|{v_txt}|")

    lines.extend(["", "## 各エリアの詳細データ", ""])

    for a in areas:
        d = data[a]
        lines.append(f"### {a}")
        badges = []
        if d["bosses"]:
            badges.append('<span class="sf-area-badge sf-area-badge--boss">ボス出現</span>')
        if d["shops"]:
            badges.append('<span class="sf-area-badge sf-area-badge--shop">ショップあり</span>')
        if d["traders"]:
            badges.append('<span class="sf-area-badge">カードトレーダー</span>')
        if badges:
            lines.append('<div class="sf-area-badges">' + "".join(badges) + '</div>')
            lines.append("")

        has_any = any(d[k] for k in ("bosses", "hp", "weapons", "cards", "shops", "traders", "viruses", "events"))
        if not has_any:
            lines.append("- ※現時点では基本エリア枠のみ掲載しています（出現ウイルス・ミステリーデータ等の情報提供はページ下部フォームから歓迎しています）。")
            lines.append("")
            continue

        if d["bosses"]:
            lines.append("**出現ボス**（詳細は [ボスキャラ一覧](docs/ボスキャラ)）")
            for bname, bloc, bdrop in d["bosses"]:
                lines.append(f"- **{bname}**（{bloc}）— 入手チップ: {bdrop}")
            lines.append("")

        items_out = []
        for label, note in d["hp"]:
            items_out.append(f"**HPメモリ {label}**: {note}（[HPメモリ](docs/HPメモリ)）")
        for wname, wstat, wloc in d["weapons"]:
            items_out.append(f"**武器「{wname}」**（{wstat}）: {wloc}（[ウォーロックの武器](docs/ウォーロックの武器)）")
        for cname, csrc in d["cards"]:
            items_out.append(f"**カード「{cname}」**: {csrc}（[ライブラリ](docs/ライブラリ)）")
        if items_out:
            lines.append("**入手アイテム・ミステリーウェーブ**")
            for it in items_out:
                lines.append(f"- {it}")
            lines.append("")

        if d["shops"]:
            lines.append("**ショップ品揃え**（詳細は [ショップ一覧](docs/ショップ)）")
            for sname, sitems in d["shops"]:
                lines.append(f"- **{sname}**: " + "、".join(sitems))
            lines.append("")

        if d["traders"]:
            lines.append("**カードトレーダー**（詳細は [カードトレーダー](docs/カードトレーダー)）")
            for tname, tloc, ttim in d["traders"]:
                lines.append(f"- **{tname}**（{tloc}／{ttim}）")
            lines.append("")

        if d["viruses"]:
            lines.append("**出現ウイルス**（詳細は [ウイルス一覧](docs/ウイルス)）")
            lines.append("")
            lines.append("|ウイルス名|入手カード|")
            lines.append("|---|---|")
            for vname, vcard in d["viruses"]:
                lines.append(f"|{vname}|{vcard}|")
            lines.append("")

        if d["events"]:
            lines.append("**トランサーイベント（依頼）**（詳細は [トランサーイベント一覧](docs/トランサーイベント)）")
            lines.append("")
            lines.append("|人名|解決法|報酬|")
            lines.append("|---|---|---|")
            for ename, esol, erew in d["events"]:
                lines.append(f"|{ename}|{esol}|{erew}|")
            lines.append("")

    lines.append("---")
    lines.append("[← 全マップ一覧へ戻る](docs/マップ)")
    open(os.path.join(rdir, "_index.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"Generated ryusei region page: {reg['slug']} ({len(areas)} areas)")

# Generate hub page マップ/_index.md
os.makedirs(os.path.join(BASE, "マップ"), exist_ok=True)
hub_lines = [
    "---",
    'title: "マップ"',
    'seoTitle: "【流星のロックマン1】マップ・エリア攻略一覧（全7地域・うちゅうくうかんの電波）｜CHIPCOM"',
    'description: "『流星のロックマン（初代）』の全7地域エリア別逆引き攻略まとめ。コダマタウン、アマケン、コダマ小学校、ヤシブタウン・103デパート、ドリームアイランド、宇宙ステーション、うちゅうくうかんの電波を網羅。"',
    "date: 2027-01-01T22:00:00+09:00",
    "lastmod: 2027-01-01T22:00:00+09:00",
    'slug: "マップ"',
    "draft: false",
    "weight: 185",
    "---",
    "# マップ・エリア攻略一覧",
    "",
    "『流星のロックマン（初代）』の全7地域について、サイト内の既存データベースからエリア別に逆引きした出現ウイルス・ボス・HPメモリ・武器・ショップ・トランサーイベントの攻略まとめです。",
    "",
    "## ワールドガイド図",
    "",
    build_world_svg(),
    "",
    "## 地域別エリア攻略",
    "",
    '<div class="sf-region-grid">',
]

for reg in REGIONS:
    areas = reg["areas"]
    b_cnt = sum(len(data[a]["bosses"]) for a in areas)
    v_cnt = sum(len(data[a]["viruses"]) for a in areas)
    i_cnt = sum(len(data[a]["hp"]) + len(data[a]["cards"]) + len(data[a]["weapons"]) + len(data[a]["events"]) for a in areas)
    hub_lines.append(
        f'<a class="sf-region-card" href="{reg["slug"]}/">'
        f'<span class="sf-region-card__title">{html.escape(reg["title"])}</span>'
        f'<span class="sf-region-card__meta">{len(areas)}エリア / ボス{b_cnt}件 / ウイルス{v_cnt}件 / 入手・依頼{i_cnt}件</span>'
        f'<span class="sf-region-card__desc">{html.escape(reg["summary"])}</span>'
        f'</a>'
    )

hub_lines.append("</div>")
hub_lines.append("")
hub_lines.append("## 関連データベース")
hub_lines.append("")
hub_lines.append("- [ストーリー攻略チャート一覧（第1話〜第8話）](docs/ストーリー攻略)")
hub_lines.append("- [ボスキャラ出現場所一覧（EX・SP・サテライト管理者）](docs/ボスキャラ)")
hub_lines.append("- [ウイルス一覧](docs/ウイルス) ／ [ライブラリ一覧](docs/ライブラリ) ／ [HPメモリ一覧](docs/HPメモリ)")
hub_lines.append("- [トランサーイベント一覧](docs/トランサーイベント) ／ [ショップ一覧](docs/ショップ)")

open(os.path.join(BASE, "マップ/_index.md"), "w", encoding="utf-8").write("\n".join(hub_lines) + "\n")
print("Generated ryusei マップ/_index.md successfully")
