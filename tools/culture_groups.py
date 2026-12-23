"""Chapter grouping for idiom stories, shared by seed_culture, sync_data and playground.

The order of groups defines both the chapter order (CULT-07 .. CULT-11) and
the order, hence the codes I01..I60, of the 60 idioms in data/culture.json.
"""

from __future__ import annotations

IDIOM_GROUPS = [
    {
        "key": "persistence",
        "label": "坚持与志向篇",
        "stage": "中华成语馆·坚持篇",
        "title": "坚持与志向",
        "file": "07-idioms-persistence.md",
        "code": "CULT-07",
        "ids": [
            "yugong",
            "jingwei",
            "nuxia",
            "kuafu",
            "chishui",
            "caimeng",
            "wanjx",
            "yuechuddn",
            "pofu",
            "woxin",
            "wenjiqiwu",
            "dishichuan",
        ],
    },
    {
        "key": "wisdom",
        "label": "思辨与智慧篇",
        "stage": "中华成语馆·智慧篇",
        "title": "思辨与智慧",
        "file": "08-idioms-wisdom.md",
        "code": "CULT-08",
        "ids": [
            "sleon",
            "nanji",
            "jingdiwa",
            "lougenpi",
            "zhangonglong",
            "huaibi",
            "dengdryan",
            "beizhou",
            "aici",
            "shouzhudaitu",
            "bamiaozhuzhang",
            "kezhouqiujian",
        ],
    },
    {
        "key": "character",
        "label": "品格与礼让篇",
        "stage": "中华成语馆·品格篇",
        "title": "品格与礼让",
        "file": "09-idioms-character.md",
        "code": "CULT-09",
        "ids": [
            "rangli",
            "shulujx",
            "quanludi",
            "shenjdeng",
            "banjhan",
            "gourohudan",
            "muhuan",
            "houshi",
            "zixiangmaodun",
            "maiduhuanzhu",
            "lanyu",
            "zhengren",
        ],
    },
    {
        "key": "learning",
        "label": "勤学与好习惯篇",
        "stage": "中华成语馆·勤学篇",
        "title": "勤学与好习惯",
        "file": "10-idioms-learning.md",
        "code": "CULT-10",
        "ids": [
            "zaobi",
            "nangying",
            "shoubu",
            "weibian",
            "tiechumo",
            "shuneng",
            "zhuanxin",
            "feiqin",
            "wengu",
            "xueeryan",
            "chengmen",
            "kaijuan",
        ],
    },
    {
        "key": "nature",
        "label": "自然与动物篇",
        "stage": "中华成语馆·自然篇",
        "title": "自然与动物",
        "file": "11-idioms-nature.md",
        "code": "CULT-11",
        "ids": [
            "hujiahuwei",
            "jinggong",
            "zhaosansi",
            "yubang",
            "tanglang",
            "helijiqun",
            "qianlv",
            "wangyang",
            "dongshi",
            "xiongyouchengzhu",
            "qirenyoutian",
            "zoumaguanghua",
        ],
    },
]

MYTH_GROUPS = [
    {
        "key": "creation",
        "stage": "中华神话馆 I",
        "title": "创世与天地",
        "file": "12-myths-creation.md",
        "code": "CULT-12",
        "ids": [
            "pangu",
            "nuwa-zaoren",
            "suiren",
            "fuxi",
            "shennong",
            "cangjie",
            "houyi",
            "chang-e",
            "yutu",
            "wugang",
        ],
    },
    {
        "key": "heroes",
        "stage": "中华神话馆 II",
        "title": "英雄与传说",
        "file": "13-myths-heroes.md",
        "code": "CULT-13",
        "ids": [
            "niulang-zhinv",
            "dayu",
            "huangdi",
            "leizu",
            "nezha",
            "baxian",
            "liyu-tiaolongmen",
            "nian-shou",
            "tianluo",
            "longwang",
        ],
    },
]

HISTORY_GROUPS = [
    {
        "key": "wisdom",
        "stage": "中华历史故事馆 I",
        "title": "智慧与创造",
        "file": "14-history-wisdom.md",
        "code": "CULT-14",
        "ids": [
            "caochong",
            "sima-guang",
            "hey-an",
            "zhugeke",
            "wangrong",
            "caozhi",
            "zhangheng",
            "zuchongzhi",
            "wangxizhi",
            "cailun",
        ],
    },
    {
        "key": "courage",
        "stage": "中华历史故事馆 II",
        "title": "勇气与远方",
        "file": "15-history-courage.md",
        "code": "CULT-15",
        "ids": [
            "bisheng",
            "lishizhen",
            "zhangqian",
            "suwu",
            "yanzi",
            "shangyang",
            "mulan",
            "yuefei",
            "zhenghe",
            "xuanzang",
        ],
    },
]


def _flatten(groups):
    return [i for g in groups for i in g["ids"]]


ALL_IDIOM_IDS = _flatten(IDIOM_GROUPS)
ALL_MYTH_IDS = _flatten(MYTH_GROUPS)
ALL_HISTORY_IDS = _flatten(HISTORY_GROUPS)

assert len(ALL_IDIOM_IDS) == 60 and len(set(ALL_IDIOM_IDS)) == 60
assert len(ALL_MYTH_IDS) == 20 and len(set(ALL_MYTH_IDS)) == 20
assert len(ALL_HISTORY_IDS) == 20 and len(set(ALL_HISTORY_IDS)) == 20
