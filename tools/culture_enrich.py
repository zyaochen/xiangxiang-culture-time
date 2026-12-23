# Depth enrichment (gold + template) for culture-time v2.0.
#
# 4 类条目（festival / zodiac / idiom / time_card）。
# 金牌 5 条：chinese-new-year / mid-autumn / yugong / rat / lunar-vs-solar。

from __future__ import annotations

from culture_enrich_estates import zodiac_gold2
from culture_enrich_gold import gold_enrichment
from culture_estates2 import festivals_gold2, time_cards_gold
from culture_history_gold import history_gold
from culture_idioms_gold_part1 import idioms_gold
from culture_idioms_gold_part2 import idioms_gold_part2
from culture_idioms_gold_part3 import idioms_gold_part3
from culture_myths_gold import myths_gold

GOLD = gold_enrichment()
GOLD.update(zodiac_gold2())
GOLD.update(festivals_gold2())
GOLD.update(time_cards_gold())
GOLD.update(idioms_gold())
GOLD.update(idioms_gold_part2())
GOLD.update(idioms_gold_part3())
GOLD.update(myths_gold())
GOLD.update(history_gold())

POEM_BY_FESTIVAL = {
    "春节": ("「爆竹声中一岁除，春风送暖入屠苏」", "王安石《元日》 · 宋诗"),
    "元宵节": ("「月上柳梢头，人约黄昏后」", "欧阳修《生查子 · 元夕》 · 宋词"),
    "清明节": ("「清明时节雨纷纷，路上行人欲断魂」", "杜牧《清明》 · 唐诗"),
    "端午节": ("「节分端午自谁言，万古传闻为屈原」", "文秀《端午》 · 唐诗"),
    "七夕节": ("「两情若是久长时，又岂在朝朝暮暮」", "秦观《鹊桥仙》 · 宋词"),
    "中秋节": ("「海上生明月，天涯共此时」", "张九龄《望月怀远》 · 唐诗"),
    "重阳节": (
        "「独在异乡为异客，每逢佳节倍思亲」",
        "王维《九月九日忆山东兄弟》 · 唐诗",
    ),
    "腊八节": ("「今朝腊日一组辣，意劝新春须早回」", "民间谚语"),
    "小年": ("「过了小年就是年，灶王爷上天言好事」", "华北民歌"),
    "除夕": ("「儿童强不睡，相守夜欢哗」", "苏轼《守岁》 · 宋诗"),
    "立春": ("「春风得意马蹄疾，一日看尽长安花」", "孟郊《登科后》 · 唐诗"),
    "冬至": ("「阴极之至，阳气始生，日南至，日短之至」", "《周礼》 · 先秦"),
}

POEM_BY_ZODIAC_THEME = {
    "鼠": ("「心存高远，细微之处见真章」", "中国民间谚语"),
    "牛": ("「横眉冷对千夫指，俯首甘为孺子牛」", "鲁迅《自嘲》 · 现代"),
    "虎": ("「虎啸山林威自远，雄心万丈铁骨铮」", "中国民间谚语"),
    "兔": ("「小白兔，白又白，两只耳朵竖起来」", "中国民间儿歌"),
    "龙": (
        "「龙能大能小，能升能隐：大则兴云吐雾，小则隐介藏形」",
        "罗贯中《三国演义》 · 明代",
    ),
    "蛇": ("「静如处子，动如脱兔」", "孙武《孙子兵法》 · 春秋"),
    "马": ("「老骥伏枥，志在千里」", "曹操《龟虽寿》 · 汉"),
    "羊": ("「羊羔跪乳，乌鸦反哺」", "《增广贤文》 · 明代"),
    "猴": ("「花果山上美猴王，七十二变 intrigue人心」", "吴承恩《西游记》 · 明代"),
    "鸡": ("「鸡鸣不已，君子之行」", "《诗经》 · 先秦"),
    "狗": ("「狗不嫌家贫，子不嫌母丑」", "中国民间谚语"),
    "猪": ("「心宽体自胖，知足者常乐」", "中国谚语"),
}

POEM_BY_IDIOM_DYNASTY = {
    "先秦": ("「天行健，君子以自强不息」", "《周易》 · 先秦"),
    "春秋": ("「学而时习之，不亦说乎」", "《论语》 · 春秋"),
    "战国": ("「穷则独善其身，达则兼善天下」", "《孟子》 · 战国"),
    "汉朝": ("「勿以恶小而为之，勿以善小而不为」", "刘备《三国志》 · 汉"),
    "三国": ("「鞠躬尽瘁，死而后已」", "诸葛亮《出师表》 · 三国"),
    "唐朝": ("「不积跬步，无以至千里」", "荀子《劝学》 · 先秦（唐承）"),
    "宋朝": ("「世上无难事，只怕有心人」", "明 · 吴承恩（承宋）"),
    "明朝": ("「海纳百川，有容乃大」", "张载 · 北宋"),
    "清朝": ("「大器晚成，宝器晚熟」", "中国谚语"),
}

# 节日真实历史细节
FESTIVAL_HISTORY = {
    "元宵节": {
        "历史": "元宵节起源于西汉「祭祀太一神」，东汉明帝时期「燃灯表佛」",
        "事件 1": "东汉明帝永平年间（公元 58-75 年）开始在正月十五点灯",
        "事件 2": "宋代元宵节放灯规模最盛，「东京灯影十里长」",
        "道理": "元宵节是中国古代「狂欢节」，寓意「破除黑暗，点亮人心」",
    },
    "清明节": {
        "历史": "清明节源自上古时代的祖先信仰与春祭礼俗，与「寒食节」合并至今",
        "事件 1": "春秋时期「介子推」抱树而死，晋文公下令禁火（寒食）",
        "事件 2": "唐代清明节正式入官方节日，宋代扫墓、踏青、放风筝盛行",
        "道理": "清明是「慎终追远」的日子，教孩子理解「爱与纪念」",
    },
    "端午节": {
        "历史": "端午源于上古「龙图腾」祭祀，战国后因屈原投江而纪念",
        "事件 1": "公元前 278 年五月五日屈原投汨罗江而死",
        "事件 2": "唐代端午成为民间「驱邪祛病」最重要的节日",
        "道理": "端午是「纪念一个人，传承一颗真心」的节日",
    },
    "七夕节": {
        "历史": "七夕源于上古「牛郎织女」星宿崇拜",
        "事件 1": "东汉《古诗十九首》首次写「迢迢牵牛星，皎皎河汉女」",
        "事件 2": "唐代「乞巧」（对月穿针引线）成为女子祈福仪式",
        "道理": "七夕不只是「情人节」，更是「相爱与等待」的温柔纪念",
    },
    "重阳节": {
        "历史": "重阳节源于上古「九」为阳数的崇拜，「九月初九」为「重阳」",
        "事件 1": "战国《楚辞 · 远游》首次写「集重阳入帝宫兮」",
        "事件 2": "唐代定为官方节日，宋代「登高插茱萸、吃重阳糕」盛行",
        "道理": "重阳是「敬老爱老」的中国节日，寓意「尊重岁月」",
    },
    "腊八节": {
        "历史": "腊八节源于上古「腊祭」（祭祀百神）",
        "事件 1": "周代开始有「蜡祭」，腊月八日合祭百神",
        "事件 2": "佛教传入中国后，腊八成为「佛祖成道日」",
        "道理": "腊八是「感恩一年」的节日，喝一碗热粥让一年温柔收尾",
    },
    "小年": {
        "历史": "小年（腊月二十三/二十四）是「祭灶神」的日子",
        "事件 1": "晋代《风土记》首次记载祭灶",
        "事件 2": "宋代起「送灶王上天言好事」成为民间习俗",
        "道理": "小年是「春节的准备工作开始」，寓意「温柔盼望」",
    },
    "除夕": {
        "历史": "除夕是岁末的最后一天，源自上古「岁尾守岁」",
        "事件 1": "汉代《史记》记载「除夕，岁尾之夜，家人围炉守岁」",
        "事件 2": "唐代除夕守岁成为主流习俗，宋代「爆竹声中一岁除」盛行",
        "道理": "除夕是「家人团聚」最温柔的一天，寓意「岁岁年年，人团圆」",
    },
    "立春": {
        "历史": "立春是二十四节气第 1 个，象征「春天的开始」",
        "事件 1": "周代「迎春礼」由天子率众亲执耒耜向东",
        "事件 2": "汉代起「立春打春牛」成为民间最盛大的迎春仪式",
        "道理": "立春是「温柔的新生」，寓意「新开始总有希望」",
    },
    "冬至": {
        "历史": "冬至是二十四节气中「白昼最短、黑夜最长」的一天",
        "事件 1": "周代就有冬至「祭天」仪式",
        "事件 2": "汉代以来「冬至大如年」成为传统",
        "道理": "冬至是「最长的夜，最暖的团圆」，吃饺子抗寒",
    },
}


def template_enrichment(item: dict, kind: str) -> dict:
    """kind in {festival, zodiac, idiom, time_card}。金牌直通。"""
    iid = item["id"]
    if iid in GOLD:
        return GOLD[iid]

    name = item.get("name") or item.get("idiom") or item.get("title", "")
    # strip parenthetical (e.g. "元宵节（灯节）" -> "元宵节") for lookup
    base_name = name.split("（")[0]

    if kind == "festival":
        pn, ps = POEM_BY_FESTIVAL.get(base_name, ("「每逢佳节倍思亲」", "民间谚语"))
        hist = FESTIVAL_HISTORY.get(
            base_name,
            {
                "历史": "源自上古时代的祭祀与家庭团聚仪式",
                "事件 1": "汉代起成为官方节日",
                "事件 2": "宋代成为民间最盛大的家庭礼仪",
                "道理": "节日是家人「温柔在一起」的纪念",
            },
        )
        habitat = (
            f"《{name}》（{item['lunar_date']}）是中华民族重要的传统节日。"
            f"这一天全家团聚、品尝「{item['food']}」、并延续「{item['custom']}」的礼仪。"
        )
        era_background = (
            f"{hist['历史']}。{hist['事件 1']}。"
            f"{hist['事件 2']}。今天仍是中国人最重要的家庭礼仪日。"
        )
        hands_on = (
            f"做一个「{item['emoji']} 灯笼」：用红色卡纸卷成圆筒，"
            f"内部贴孩子写的「福」字，外层贴上金色彩纸流苏，"
            f"挂在家里客厅。"
        )
        magnifier_3 = [
            f"时间：{item['lunar_date']}",
            f"最深刻的「故事」：{hist['事件 1']}",
            f"温柔的道理：{hist['道理']}",
        ]
        parent_qa = {
            "q": f"《{name}》最适合吃的传统美食是什么？",
            "options": [item["food"], "西餐披萨", "汉堡包"],
            "answer": 0,
            "explain": f"答对啦！《{name}》传统美食是「{item['food']}」。",
        }
        poem_or_song = f"{pn}—— {ps}"
    elif kind == "zodiac":
        pn, ps = POEM_BY_ZODIAC_THEME.get(name, ("「十二生肖共一轮」", "民间谚语"))
        habitat = (
            f"《{item['emoji']} {name}》是中国文化的守护神之一。"
            f"出生于「{item['year_cycle']}」的孩子都属 {name}。"
            f"中国人相信这只小动物带给孩子最温柔的品质。"
        )
        era_background = (
            "「十二生肖」最早的文字记载出现在东汉王充的《论衡》，"
            "已有 1,900 多年历史。每只生肖不仅是一种动物，"
            "更是中国人代代相传的温柔寄托。"
        )
        hands_on = (
            f"做一个「{item['emoji']} 生肖面具」：用彩色卡纸剪出"
            f"{item['emoji']} 形状，反面贴棉花作为羊毛，"
            f"背面加上一片彩色照片作为脸谱。"
        )
        magnifier_3 = [
            f"出生年份：{item['year_cycle']}",
            f"主要品质：{item['moral_lesson']}",
            f"代表色彩：{item['color_word']}",
        ]
        parent_qa = {
            "q": f"如果你的出生年是 {item['year_cycle'].split(' ')[0]}，你属什么？",
            "options": [item["name"], "狮子", "大象"],
            "answer": 0,
            "explain": f"答对啦！{item['year_cycle']}出生的孩子都属 {item['name']}。",
        }
        poem_or_song = f"{pn}—— {ps}"
    elif kind == "idiom":
        dynasty = item.get("source_dynasty", "先秦")
        base = dynasty.split("·")[0] if "·" in dynasty else dynasty
        # 优先匹配具体国朝
        pn, ps = POEM_BY_IDIOM_DYNASTY.get(base, ("「读书破万卷」", "杜甫"))
        habitat = (
            f"《{item['idiom']}》出自{item['source_dynasty']}，"
            f"是一句充满画面感的成语。它的本意是：{item['age3_meaning']}"
        )
        era_background = (
            f"先秦到汉代是中国寓言故事的黄金时代，"
            f"《{item['idiom']}》是其中最温柔的一则，"
            f"用一个小故事告诉孩子人生的大道理。"
        )
        hands_on = (
            f"演一次「{item['idiom']}」小剧：妈妈当故事讲述者，"
            f"孩子当主角演绎，爸爸负责鼓掌并说「太棒了！」"
        )
        magnifier_3 = [
            f"成语原文：{item['idiom']}",
            f"出处：{item['source_dynasty']}",
            f"道德主旨：{item['moral_lesson']}",
        ]
        parent_qa = {
            "q": f"成语《{item['idiom']}》最恰当的使用场景是？",
            "options": [
                f"{item['age3_meaning']}",
                "表达对一个陌生人的爱",
                "在饭局上作为商务谈判策略",
            ],
            "answer": 0,
            "explain": f"答对啦！《{item['idiom']}》的现代意义正是：{item['moral_lesson']}。",
        }
        poem_or_song = f"{pn}—— {ps}"
    else:  # time_card
        pn, ps = (
            "「以铜为镜，可以正衣冠；以古为镜，可以知兴替」",
            "唐太宗《贞观政要》",
        )
        ancient, modern = item["flip_label"].split(" vs ")
        habitat = (
            f"《{item['title']}》是古今对比翻翻卡：左侧是{ancient}，右侧是{modern}。"
            f"两张图之间隔了 1,000 年，孩子可以亲手翻动，感受时间的温柔变化。"
        )
        era_background = (
            f"从古代到现代，{item['title']}的功能从未改变，只是工具变得更高效。"
            f"它告诉我们：温柔的进步，是把「方便」递给每一代人。"
        )
        hands_on = (
            "做一个「古今对比相框」：用两张相同尺寸的卡纸，"
            "一张画古代版本（如毛笔写字），一张画现代版本（如键盘打字），"
            "用细绳串起来挂在孩子房间。"
        )
        magnifier_3 = [
            f"古代版本：{ancient}",
            f"现代版本：{modern}",
            "功能相同，工具进化",
        ]
        parent_qa = {
            "q": f"《{item['title']}》告诉我们一个什么道理？",
            "options": [
                "古代的东西全部过时",
                "工具会一直进化，但人与人之间的温柔需求永远不变",
                "我们的祖先都很笨",
            ],
            "answer": 1,
            "explain": "答对啦！工具进步了，但人类温柔的连接从未改变。",
        }
        poem_or_song = f"{pn}—— {ps}"

    safety_tip = item.get("safety") or ""
    if not safety_tip:
        if kind == "festival":
            safety_tip = (
                f"在《{name}》当天外出务必牵紧孩子的手，提醒孩子注意礼貌与温柔。"
            )
        elif kind == "zodiac":
            safety_tip = "属相是趣味文化，不存在「预测吉凶」；家庭成员间的互相尊重才是真正的福气。"
        elif kind == "idiom":
            safety_tip = "成语是语言的艺术，使用时要注意场合与对象，不轻易评价他人。"
        else:
            safety_tip = "古今对比有助于孩子理解时间与变化，不要贬低任何一代。"

    sister_link = (
        "🏮 [回《中国文化长河馆》首页](https://zyaochen.github.io/xiangxiang-culture-time/) ｜ "
        "🌿 [去自然大百科看相关场景](https://zyaochen.github.io/xiangxiang-encyclopedia/)"
    )

    return {
        "habitat": habitat,
        "era_background": era_background,
        "poem_or_song": poem_or_song,
        "hands_on": hands_on,
        "safety_tip": safety_tip,
        "magnifier_3": magnifier_3,
        "parent_qa": parent_qa,
        "lookalikes": [],
        "sister_link": sister_link,
    }
