"""
算命大师 — 后端主入口
FastAPI + 排盘引擎 + AI 解读
"""
import random
import hashlib
import time
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from qian_library import QIAN_LIBRARY
from ai_reader import (
    ai_interpret, build_chouqian_prompt, build_tarot_prompt,
    build_meihua_prompt, build_bazi_prompt,
    generate_image, vision_analyze,
)

app = FastAPI(title="算命大师", version="0.1.0")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


# ---- 抽签 ----
@app.post("/api/chouqian")
async def chouqian(wish: str = ""):
    """观音灵签：随机抽签 + 返回签文"""
    seed = int(hashlib.md5(f"{wish}{time.time()}".encode()).hexdigest(), 16)
    rng = random.Random(seed)
    qian_num = rng.randint(1, 100)
    qian = QIAN_LIBRARY[qian_num]

    return {
        "number": qian_num,
        "ji_xiong": qian["ji_xiong"],
        "poem": qian["poem"],
        "interpret": qian["interpret"],
        "wish": wish,
    }


# ---- 塔罗牌 大阿尔卡纳 22张 ----
TAROT_CARDS = {
    # 大阿尔卡纳 22张
    0: {"name": "愚者", "element": "风", "upright": "新的开始、冒险、天真、自由", "reversed": "鲁莽、轻率、不负责任"},
    1: {"name": "魔术师", "element": "风", "upright": "创造力、技巧、意志力、自信", "reversed": "欺骗、能力不足、计划受阻"},
    2: {"name": "女祭司", "element": "水", "upright": "直觉、智慧、神秘、内在认知", "reversed": "隐藏的秘密、肤浅、情感封闭"},
    3: {"name": "女皇", "element": "土", "upright": "丰饶、母性、美丽、自然", "reversed": "依赖、创造力受阻、情感贫瘠"},
    4: {"name": "皇帝", "element": "火", "upright": "权威、结构、控制、父性", "reversed": "暴政、僵化、滥用权力"},
    5: {"name": "教皇", "element": "土", "upright": "传统、信仰、教育、精神指引", "reversed": "叛逆、非传统、盲目追随"},
    6: {"name": "恋人", "element": "风", "upright": "爱、和谐、关系、价值观选择", "reversed": "分离、不和谐、价值观冲突"},
    7: {"name": "战车", "element": "水", "upright": "胜利、意志力、决心、控制", "reversed": "失控、失败、攻击性"},
    8: {"name": "力量", "element": "火", "upright": "勇气、耐心、内在力量、同情", "reversed": "软弱、自我怀疑、缺乏自律"},
    9: {"name": "隐士", "element": "土", "upright": "内省、寻求真理、独处、指引", "reversed": "孤立、逃避、恐惧"},
    10: {"name": "命运之轮", "element": "火", "upright": "命运转折、循环、好运、宿命", "reversed": "厄运、抵抗改变、恶性循环"},
    11: {"name": "正义", "element": "风", "upright": "公平、真理、因果、法律", "reversed": "不公、逃避责任、偏见"},
    12: {"name": "倒吊人", "element": "水", "upright": "牺牲、换个角度看问题、等待", "reversed": "无谓牺牲、停滞、固执"},
    13: {"name": "死神", "element": "水", "upright": "结束、转变、重生、放下", "reversed": "抗拒改变、停滞、恐惧转变"},
    14: {"name": "节制", "element": "火", "upright": "平衡、适度、耐心、和谐", "reversed": "失衡、过度、缺乏节制"},
    15: {"name": "恶魔", "element": "土", "upright": "束缚、物质主义、欲望、阴影", "reversed": "摆脱束缚、觉醒、重获自由"},
    16: {"name": "高塔", "element": "火", "upright": "突变、崩塌、启示、觉醒", "reversed": "避免灾难、恐惧改变、勉强维持"},
    17: {"name": "星星", "element": "风", "upright": "希望、灵感、宁静、治愈", "reversed": "绝望、缺乏信心、失去方向"},
    18: {"name": "月亮", "element": "水", "upright": "幻觉、恐惧、潜意识、直觉", "reversed": "释疑、克服恐惧、真相浮现"},
    19: {"name": "太阳", "element": "火", "upright": "快乐、成功、活力、光明", "reversed": "暂时挫折、情绪低落、过于乐观"},
    20: {"name": "审判", "element": "火", "upright": "觉醒、重生、召唤、宽恕", "reversed": "自我怀疑、拒绝召唤、遗憾"},
    21: {"name": "世界", "element": "土", "upright": "完成、整合、成就、旅行", "reversed": "未完成、缺少闭环、拖延"},
    # 小阿尔卡纳 56张 — 宝剑组(风)
    "sword_ace": {"name": "宝剑王牌", "element": "风", "upright": "清晰的思维、突破、真理", "reversed": "混乱、误解、思维不清"},
    "sword_2": {"name": "宝剑二", "element": "风", "upright": "两难抉择、平衡、僵局", "reversed": "优柔寡断、拖延、逃避选择"},
    "sword_3": {"name": "宝剑三", "element": "风", "upright": "心碎、悲痛、分离、创伤", "reversed": "释怀、愈合、放下伤痛"},
    "sword_4": {"name": "宝剑四", "element": "风", "upright": "休息、冥想、暂时的退缩", "reversed": "躁动不安、急于行动、失眠"},
    "sword_5": {"name": "宝剑五", "element": "风", "upright": "冲突、争吵、不光彩的胜利", "reversed": "和解、妥协、放下争执"},
    "sword_6": {"name": "宝剑六", "element": "风", "upright": "过渡、疗愈之旅、向前看", "reversed": "停滞、无法放手、困境"},
    "sword_7": {"name": "宝剑七", "element": "风", "upright": "计谋、策略、暗中行动", "reversed": "暴露、计谋败露、坦诚"},
    "sword_8": {"name": "宝剑八", "element": "风", "upright": "束缚、困惑、自我限制", "reversed": "解脱、自由、打破枷锁"},
    "sword_9": {"name": "宝剑九", "element": "风", "upright": "焦虑、噩梦、恐惧、内疚", "reversed": "释怀、希望来临、克服恐惧"},
    "sword_10": {"name": "宝剑十", "element": "风", "upright": "终结、崩溃、最糟糕的时刻", "reversed": "反弹、重生、黎明将至"},
    "sword_page": {"name": "宝剑侍从", "element": "风", "upright": "好奇心、新想法、求知欲", "reversed": "浮躁、轻信、缺乏深度"},
    "sword_knight": {"name": "宝剑骑士", "element": "风", "upright": "果断行动、敏捷、冲劲", "reversed": "冲动、鲁莽、不计后果"},
    "sword_queen": {"name": "宝剑皇后", "element": "风", "upright": "理智、独立、敏锐的判断", "reversed": "冷漠、刻薄、感情压抑"},
    "sword_king": {"name": "宝剑国王", "element": "风", "upright": "权威、智慧、公正的领导", "reversed": "专制、滥用智力、残酷"},
    # 圣杯组(水)
    "cup_ace": {"name": "圣杯王牌", "element": "水", "upright": "新感情、爱的开端、富足", "reversed": "情感空虚、爱的流失、失望"},
    "cup_2": {"name": "圣杯二", "element": "水", "upright": "结合、伙伴关系、相爱", "reversed": "分手、不和、信任破裂"},
    "cup_3": {"name": "圣杯三", "element": "水", "upright": "庆祝、友谊、团聚、欢乐", "reversed": "过度放纵、孤立、不和谐"},
    "cup_4": {"name": "圣杯四", "element": "水", "upright": "沉思、冷漠、不满现状", "reversed": "觉醒、新机遇、重新投入"},
    "cup_5": {"name": "圣杯五", "element": "水", "upright": "失落、悲伤、悔恨、遗憾", "reversed": "接受、释怀、重新出发"},
    "cup_6": {"name": "圣杯六", "element": "水", "upright": "怀旧、回忆、童年的纯真", "reversed": "沉溺过去、无法成长"},
    "cup_7": {"name": "圣杯七", "element": "水", "upright": "幻想、选择、诱惑", "reversed": "清醒、决断、面对现实"},
    "cup_8": {"name": "圣杯八", "element": "水", "upright": "离开、追寻更高意义", "reversed": "恐惧离开、犹豫不决"},
    "cup_9": {"name": "圣杯九", "element": "水", "upright": "愿望达成、满足、快乐", "reversed": "不满意、贪婪、空虚"},
    "cup_10": {"name": "圣杯十", "element": "水", "upright": "家庭和谐、幸福圆满", "reversed": "家庭不和、破碎的梦"},
    "cup_page": {"name": "圣杯侍从", "element": "水", "upright": "创意灵感、好消息、柔情", "reversed": "情绪化、不切实际、早恋"},
    "cup_knight": {"name": "圣杯骑士", "element": "水", "upright": "浪漫、追求理想、热忱", "reversed": "欺骗、情绪波动、不切实际"},
    "cup_queen": {"name": "圣杯皇后", "element": "水", "upright": "体贴、直觉、温柔", "reversed": "依赖、情感勒索、过度敏感"},
    "cup_king": {"name": "圣杯国王", "element": "水", "upright": "慈爱、智慧、情感成熟", "reversed": "操纵、情绪勒索、虚伪"},
    # 权杖组(火)
    "wand_ace": {"name": "权杖王牌", "element": "火", "upright": "新事业、行动力、创造力", "reversed": "拖延、错过机会、劲头不足"},
    "wand_2": {"name": "权杖二", "element": "火", "upright": "规划、远见、选择方向", "reversed": "惧怕未知、缺乏计划"},
    "wand_3": {"name": "权杖三", "element": "火", "upright": "远航、扩张、展望未来", "reversed": "计划受挫、延误、短视"},
    "wand_4": {"name": "权杖四", "element": "火", "upright": "庆祝、安定、成家", "reversed": "不安定、搬迁、关系危机"},
    "wand_5": {"name": "权杖五", "element": "火", "upright": "竞争、冲突、挑战", "reversed": "内讧、逃避竞争、妥协"},
    "wand_6": {"name": "权杖六", "element": "火", "upright": "胜利、认可、凯旋归来", "reversed": "骄傲、失败、不被认可"},
    "wand_7": {"name": "权杖七", "element": "火", "upright": "坚守、防御、勇气", "reversed": "崩溃、放弃抵抗、失去阵地"},
    "wand_8": {"name": "权杖八", "element": "火", "upright": "快速行动、进展、讯息到来", "reversed": "延迟、混乱、沟通不畅"},
    "wand_9": {"name": "权杖九", "element": "火", "upright": "警惕、坚持、最后的防线", "reversed": "偏执、筋疲力尽、放弃"},
    "wand_10": {"name": "权杖十", "element": "火", "upright": "负担过重、压力、责任", "reversed": "卸下重担、减压、放手"},
    "wand_page": {"name": "权杖侍从", "element": "火", "upright": "热情、探险精神、新消息", "reversed": "缺乏方向、半途而废"},
    "wand_knight": {"name": "权杖骑士", "element": "火", "upright": "冒险、冲动、热情追求", "reversed": "急躁、好斗、计划失控"},
    "wand_queen": {"name": "权杖皇后", "element": "火", "upright": "自信、魅力、温暖", "reversed": "傲慢、嫉妒、情绪不稳定"},
    "wand_king": {"name": "权杖国王", "element": "火", "upright": "领导力、远见、创业精神", "reversed": "专横、自大、缺乏耐心"},
    # 星币组(土)
    "coin_ace": {"name": "星币王牌", "element": "土", "upright": "新财富、物质机会、稳定", "reversed": "错失机会、财务不稳定"},
    "coin_2": {"name": "星币二", "element": "土", "upright": "平衡、多任务、灵活应变", "reversed": "失衡、超负荷、财务混乱"},
    "coin_3": {"name": "星币三", "element": "土", "upright": "团队合作、技艺精进、规划", "reversed": "各自为政、质量低下、懒散"},
    "coin_4": {"name": "星币四", "element": "土", "upright": "节俭、守财、安全感", "reversed": "吝啬、过度控制、贪婪"},
    "coin_5": {"name": "星币五", "element": "土", "upright": "困苦、孤独、物质匮乏", "reversed": "转机、求助、走出困境"},
    "coin_6": {"name": "星币六", "element": "土", "upright": "慷慨、分享、接受帮助", "reversed": "施舍、不公、债务"},
    "coin_7": {"name": "星币七", "element": "土", "upright": "耐心、评估、等待收获", "reversed": "焦虑、不满足、白费功夫"},
    "coin_8": {"name": "星币八", "element": "土", "upright": "勤奋、专注、技艺磨练", "reversed": "懒散、粗制滥造、动机缺失"},
    "coin_9": {"name": "星币九", "element": "土", "upright": "独立、享受成果、自足", "reversed": "依赖他人、挥霍、空虚"},
    "coin_10": {"name": "星币十", "element": "土", "upright": "家族繁荣、传承、长期成功", "reversed": "家庭纠纷、遗产问题、衰落"},
    "coin_page": {"name": "星币侍从", "element": "土", "upright": "学习、勤奋、脚踏实地", "reversed": "叛逆、学业荒废、不耐烦"},
    "coin_knight": {"name": "星币骑士", "element": "土", "upright": "可靠、务实、循序渐进", "reversed": "平庸、不思进取、墨守成规"},
    "coin_queen": {"name": "星币皇后", "element": "土", "upright": "富足、善管理、温暖", "reversed": "过度重视物质、缺乏安全感"},
    "coin_king": {"name": "星币国王", "element": "土", "upright": "财富、稳重、成功商人", "reversed": "贪婪、唯利是图、腐败"},
}

TAROT_SPREADS = {
    "single": {"name": "单张指引", "count": 1, "positions": ["当下指引"]},
    "three":  {"name": "时间之箭", "count": 3, "positions": ["过去", "现在", "未来"]},
    "celtic": {"name": "凯尔特十字", "count": 10, "positions": [
        "现状", "阻碍", "根源", "过去", "目标", "未来",
        "自我", "环境", "希望/恐惧", "结果"
    ]},
}


@app.get("/api/tarot/spreads")
async def tarot_spreads():
    return TAROT_SPREADS


@app.post("/api/tarot/draw")
async def tarot_draw(spread: str = "three"):
    """塔罗抽牌"""
    if spread not in TAROT_SPREADS:
        spread = "three"

    spread_info = TAROT_SPREADS[spread]
    count = spread_info["count"]
    positions = spread_info["positions"]

    seed = int(hashlib.md5(f"tarot{time.time()}".encode()).hexdigest(), 16)
    rng = random.Random(seed)
    drawn = rng.sample(list(TAROT_CARDS.keys()), count)

    cards = []
    for i, card_id in enumerate(drawn):
        is_reversed = rng.random() < 0.4  # 40% 概率逆位
        card = TAROT_CARDS[card_id]
        cards.append({
            "id": card_id,
            "name": card["name"],
            "element": card["element"],
            "reversed": is_reversed,
            "meaning": card["reversed"] if is_reversed else card["upright"],
            "position": positions[i] if i < len(positions) else f"位置{i+1}",
        })

    return {"spread": spread_info["name"], "cards": cards}


# ---- 梅花易数 ----
@app.post("/api/meihua")
async def meihua(num1: int = 0, num2: int = 0, num3: int = 0):
    """梅花易数：三数起卦"""
    seed = int(hashlib.md5(f"meihua{num1}{num2}{num3}{time.time()}".encode()).hexdigest(), 16)
    rng = random.Random(seed)

    if num1 == 0: num1 = rng.randint(1, 999)
    if num2 == 0: num2 = rng.randint(1, 999)
    if num3 == 0: num3 = rng.randint(1, 999)

    upper = num1 % 8 or 8
    lower = num2 % 8 or 8
    changing = num3 % 6 or 6

    TRIGRAMS = {1:"乾☰天", 2:"兑☱泽", 3:"离☲火", 4:"震☳雷", 5:"巽☴风", 6:"坎☵水", 7:"艮☶山", 8:"坤☷地"}
    upper_name = TRIGRAMS[upper]
    lower_name = TRIGRAMS[lower]

    GUA_INDEX = {}
    idx = 1
    for u in range(1, 9):
        for l in range(1, 9):
            GUA_INDEX[(u, l)] = idx
            idx += 1
    gua_num = GUA_INDEX[(upper, lower)]

    # 互卦：取2345爻（二三四五），234为下卦，345为上卦
    trigram_lines = [upper, lower]  # 需要反过来：上卦三爻+下卦三爻
    # 从下往上: 初爻(lower的初)、二(lower的中)、三(lower的上)、四(upper的初)、五(upper的中)、上(upper的上)
    # 互卦下卦 = 二三四爻, 互卦上卦 = 三四五爻
    # 简化: 互卦上卦 = 原卦三四五爻 = upper的下中上取后两位 + lower的上
    hu_upper = (lower + upper * 8 + upper * 64) % 10  # 这个算法不对，我直接用数字
    # 用数字编码：初爻到六爻用二进制
    # 上卦初=4,上卦中=5,上卦上=6; 下卦初=1,下卦中=2,下卦上=3
    # 互卦下卦 = 爻2(阴/阳) + 爻3(阴/阳) + 爻4(阴/阳)
    # 互卦上卦 = 爻3(阴/阳) + 爻4(阴/阳) + 爻5(阴/阳)

    # 简单方法：用数字模拟
    # upper=[1-8], lower=[1-8]
    # 把upper转成3爻: upper_bin = upper-1 in 3 bits
    # 把lower转成3爻: lower_bin = lower-1 in 3 bits
    # 六爻: lower_bin[0], lower_bin[1], lower_bin[2], upper_bin[0], upper_bin[1], upper_bin[2]
    # 互卦下卦 = 爻2,3,4 → lower_bin[1], lower_bin[2], upper_bin[0]
    # 互卦上卦 = 爻3,4,5 → lower_bin[2], upper_bin[0], upper_bin[1]

    def _to_bits(x):
        return [(x-1)>>2&1, (x-1)>>1&1, (x-1)&1]

    lb = _to_bits(lower)
    ub = _to_bits(upper)
    # 六爻从下往上: lb[0], lb[1], lb[2], ub[0], ub[1], ub[2]
    # 互卦下卦(爻2,3,4): lb[1], lb[2], ub[0] → bit0,bit1,bit2 → number
    # 互卦上卦(爻3,4,5): lb[2], ub[0], ub[1]
    hu_lower = lb[1]*4 + lb[2]*2 + ub[0] + 1
    hu_upper = lb[2]*4 + ub[0]*2 + ub[1] + 1

    hu_name = f"{TRIGRAMS[hu_upper]} + {TRIGRAMS[hu_lower]}"
    hu_num = GUA_INDEX[(hu_upper, hu_lower)]

    # 变卦：只有动爻那一位翻反
    changing_pos = 7 - changing  # 爻位从下往上：6=上爻,1=初爻
    # 动爻在上卦(456)还是下卦(123)?
    if changing_pos >= 4:  # 上卦的某爻
        bit_pos = changing_pos - 4  # 0,1,2
        ub_new = ub.copy()
        ub_new[bit_pos] = 1 - ub_new[bit_pos]
        bian_upper = ub_new[0]*4 + ub_new[1]*2 + ub_new[2] + 1
        bian_lower = lower
    else:  # 下卦的某爻
        bit_pos = changing_pos - 1  # 0,1,2
        lb_new = lb.copy()
        lb_new[bit_pos] = 1 - lb_new[bit_pos]
        bian_upper = upper
        bian_lower = lb_new[0]*4 + lb_new[1]*2 + lb_new[2] + 1

    bian_name = f"{TRIGRAMS[bian_upper]} + {TRIGRAMS[bian_lower]}"
    bian_num = GUA_INDEX[(bian_upper, bian_lower)]

    return {
        "numbers": [num1, num2, num3],
        "upper_gua": upper_name,
        "lower_gua": lower_name,
        "gua_number": gua_num,
        "changing_line": changing,
        "ti_gua": upper_name,
        "yong_gua": lower_name,
        "hu_gua": hu_name,
        "hu_gua_number": hu_num,
        "bian_gua": bian_name,
        "bian_gua_number": bian_num,
    }


# ---- 八字 ----
@app.post("/api/bazi")
async def bazi(year: int, month: int, day: int, hour: int = 0, gender: str = "male"):
    """八字排盘（lunar-python 精准农历 + 十神 + 大运）"""
    from lunar_python import Solar
    from bazi_knowledge import NAYIN, get_changsheng, CHANGSHENG_MEANING
    
    TIANGAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
    DIZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
    WUXING = {
        "甲":"木","乙":"木","丙":"火","丁":"火","戊":"土","己":"土",
        "庚":"金","辛":"金","壬":"水","癸":"水",
        "子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火",
        "午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水",
    }

    try:
        solar = Solar.fromYmd(year, month, day)
        lunar = solar.getLunar()
        bz = lunar.getEightChar()
        # 用 lunar-python 精准排盘
        year_gan = TIANGAN[lunar.getYearGanIndex()]
        year_zhi = DIZHI[lunar.getYearZhiIndex()]
        month_gan = TIANGAN[lunar.getMonthGanIndex()]
        month_zhi = DIZHI[lunar.getMonthZhiIndex()]
        day_gan = TIANGAN[lunar.getDayGanIndex()]
        day_zhi = DIZHI[lunar.getDayZhiIndex()]
        hour_gan = TIANGAN[lunar.getTimeGanIndex()]
        hour_zhi = DIZHI[lunar.getTimeZhiIndex()]
        # 十神（天干层面）
        shishen = {
            "年": bz.getYearShiShenGan(),
            "月": bz.getMonthShiShenGan(),
            "日": bz.getDayShiShenGan(),
            "时": bz.getTimeShiShenGan(),
        }
        # 大运
        yun = bz.getYun(0 if gender == "female" else 1)
        start_age = yun.getStartYear()
        dayun_list = yun.getDaYun()
        dayun = []
        for i, dy in enumerate(dayun_list[:4]):
            dayun.append(dy.getXun())
    except Exception as e:
        # 降级
        year_gan = TIANGAN[(year - 4) % 10]
        year_zhi = DIZHI[(year - 4) % 12]
        month_gan = TIANGAN[((year - 4) % 10 * 2 + month - 1) % 10]
        month_zhi = DIZHI[(month + 1) % 12]
        day_gan = TIANGAN[(year + month + day) % 10]
        day_zhi = DIZHI[(year + month + day) % 12]
        hour_gan = TIANGAN[((year + month + day) % 10 * 2 + hour // 2) % 10]
        hour_zhi = DIZHI[hour // 2]
        shishen = {}
        dayun = []
        start_age = 0

    day_wx = WUXING[day_gan]

    # 日主旺衰 + 用神判断
    ELEMENT_GENERATE = {"木":"水","火":"木","土":"火","金":"土","水":"金"}  # 生我的
    ELEMENT_CONTROL = {"木":"金","火":"水","土":"木","金":"火","水":"土"}   # 克我的
    ELEMENT_CHILD = {"木":"火","火":"土","土":"金","金":"水","水":"木"}      # 我生的

    pillars_wx = [WUXING[year_gan],WUXING[year_zhi],WUXING[month_gan],WUXING[month_zhi],
                  WUXING[day_gan],WUXING[day_zhi],WUXING[hour_gan],WUXING[hour_zhi]]
    support = sum(1 for w in pillars_wx if w == day_wx or w == ELEMENT_GENERATE.get(day_wx,""))
    oppose = sum(1 for w in pillars_wx if w == ELEMENT_CONTROL.get(day_wx,"") or w == ELEMENT_CHILD.get(day_wx,""))
    # 被克的也反作用（正财偏财）
    oppose += sum(1 for w in pillars_wx if ELEMENT_CONTROL.get(w,"") == day_wx)

    wang_ruo = "偏旺" if support >= oppose + 1 else "中和" if support == oppose else "偏弱"
    yong_shen = []
    if wang_ruo == "偏弱":
        yong_shen = [ELEMENT_GENERATE.get(day_wx,""), day_wx]  # 用印+比劫
    elif wang_ruo == "偏旺":
        yong_shen = [ELEMENT_CONTROL.get(day_wx,""), ELEMENT_CHILD.get(day_wx,"")]
    ji_shen = [w for w in ["木","火","土","金","水"] if w != day_wx and w not in yong_shen][:2]

    return {
        "birth": f"{year}年{month}月{day}日 {hour}时",
        "gender": gender,
        "pillars": {
            "year":  f"{year_gan}{year_zhi}",
            "month": f"{month_gan}{month_zhi}",
            "day":   f"{day_gan}{day_zhi}",
            "hour":  f"{hour_gan}{hour_zhi}",
        },
        "day_master": day_gan,
        "day_master_wuxing": day_wx,
        "wuxing_map": {
            "年柱": f"{WUXING[year_gan]}+{WUXING[year_zhi]}",
            "月柱": f"{WUXING[month_gan]}+{WUXING[month_zhi]}",
            "日柱": f"{WUXING[day_gan]}+{WUXING[day_zhi]}",
            "时柱": f"{WUXING[hour_gan]}+{WUXING[hour_zhi]}",
        },
        "shishen": shishen,
        "dayun_start_age": start_age,
        "dayun": dayun,
        "wang_ruo": wang_ruo,
        "yong_shen": yong_shen,
        "ji_shen": ji_shen,
        "nayin": {
            "年柱": f"{NAYIN[year_gan+year_zhi]}",
            "月柱": f"{NAYIN[month_gan+month_zhi]}",
            "日柱": f"{NAYIN[day_gan+day_zhi]}",
            "时柱": f"{NAYIN[hour_gan+hour_zhi]}",
        },
        "changsheng": {
            "年柱": f"{get_changsheng(year_gan, year_zhi)}({CHANGSHENG_MEANING.get(get_changsheng(year_gan, year_zhi),'')})",
            "月柱": f"{get_changsheng(month_gan, month_zhi)}({CHANGSHENG_MEANING.get(get_changsheng(month_gan, month_zhi),'')})",
            "日柱": f"{get_changsheng(day_gan, day_zhi)}({CHANGSHENG_MEANING.get(get_changsheng(day_gan, day_zhi),'')})",
            "时柱": f"{get_changsheng(hour_gan, hour_zhi)}({CHANGSHENG_MEANING.get(get_changsheng(hour_gan, hour_zhi),'')})",
        },
    }


@app.get("/api/health")
async def health():
    return {"status": "ok"}


# ---- AI 解读 ----
@app.post("/api/ai/chouqian")
async def ai_chouqian(number: int, ji_xiong: str, poem: str, interpret: str, wish: str = "",
                       apikey: str = "", apibase: str = "", apimodel: str = ""):
    qian = {"number": number, "ji_xiong": ji_xiong, "poem": poem, "interpret": interpret, "wish": wish}
    prompt = build_chouqian_prompt(qian)
    reading = await ai_interpret(prompt, apikey, apibase, apimodel)
    return {"reading": reading}


@app.post("/api/ai/tarot")
async def ai_tarot(question: str = "", cards_json: str = "[]",
                    apikey: str = "", apibase: str = "", apimodel: str = ""):
    import json
    cards = json.loads(cards_json)
    prompt = build_tarot_prompt(cards, question)
    reading = await ai_interpret(prompt, apikey, apibase, apimodel)
    return {"reading": reading}


@app.post("/api/ai/meihua")
async def ai_meihua(
    numbers: str = "", upper_gua: str = "", lower_gua: str = "",
    gua_number: int = 0, changing_line: int = 0, ti_gua: str = "", yong_gua: str = "",
    apikey: str = "", apibase: str = "", apimodel: str = "",
):
    import json
    nums = json.loads(numbers) if numbers else []
    data = {
        "numbers": nums, "upper_gua": upper_gua, "lower_gua": lower_gua,
        "gua_number": gua_number, "changing_line": changing_line,
        "ti_gua": ti_gua, "yong_gua": yong_gua,
    }
    prompt = build_meihua_prompt(data)
    reading = await ai_interpret(prompt, apikey, apibase, apimodel)
    return {"reading": reading}


@app.post("/api/ai/bazi")
async def ai_bazi(
    birth: str = "", gender: str = "male",
    year_pillar: str = "", month_pillar: str = "", day_pillar: str = "", hour_pillar: str = "",
    day_master: str = "", day_master_wuxing: str = "", wuxing_json: str = "{}",
    apikey: str = "", apibase: str = "", apimodel: str = "",
):
    import json
    data = {
        "birth": birth, "gender": gender,
        "pillars": {"year": year_pillar, "month": month_pillar, "day": day_pillar, "hour": hour_pillar},
        "day_master": day_master, "day_master_wuxing": day_master_wuxing,
        "wuxing_map": json.loads(wuxing_json),
    }
    prompt = build_bazi_prompt(data)
    reading = await ai_interpret(prompt, apikey, apibase, apimodel)
    return {"reading": reading}


# ---- AI 流式解读 (SSE) ----
from fastapi.responses import StreamingResponse
from ai_reader import ai_interpret_stream

@app.post("/api/ai/stream")
async def ai_stream(
    number: str = "", ji_xiong: str = "", poem: str = "", interpret: str = "",
    wish: str = "", typ: str = "chouqian",
    cards_json: str = "[]", question: str = "",
    numbers: str = "", upper_gua: str = "", lower_gua: str = "",
    gua_number: str = "0", changing_line: str = "",
    ti_gua: str = "", yong_gua: str = "",
    birth: str = "", gender: str = "", year_pillar: str = "", month_pillar: str = "",
    day_pillar: str = "", hour_pillar: str = "", day_master: str = "",
    day_master_wuxing: str = "", wuxing_json: str = "{}",
    apikey: str = "", apibase: str = "", apimodel: str = "",
):
    import json as _json
    if typ == "chouqian":
        q = {"number": int(number or "0"), "ji_xiong": ji_xiong, "poem": poem, "interpret": interpret, "wish": wish}
        prompt = build_chouqian_prompt(q)
    elif typ == "tarot":
        prompt = build_tarot_prompt(_json.loads(cards_json), question)
    elif typ == "meihua":
        d = {"numbers": _json.loads(numbers), "upper_gua": upper_gua, "lower_gua": lower_gua,
             "gua_number": int(gua_number or 0), "changing_line": changing_line, "ti_gua": ti_gua, "yong_gua": yong_gua}
        prompt = build_meihua_prompt(d)
    else:
        d = {"birth": birth, "gender": gender,
             "pillars": {"year": year_pillar, "month": month_pillar, "day": day_pillar, "hour": hour_pillar},
             "day_master": day_master, "day_master_wuxing": day_master_wuxing,
             "wuxing_map": _json.loads(wuxing_json)}
        prompt = build_bazi_prompt(d)

    return StreamingResponse(
        ai_interpret_stream(prompt, apikey, apibase, apimodel),
        media_type="text/plain; charset=utf-8",
    )


# ---- 图像生成 ----
@app.post("/api/image/generate")
async def api_generate_image(prompt: str, model: str = "gpt-image-2"):
    result = await generate_image(prompt, model)
    return result


# ---- 视觉分析 ----
@app.post("/api/vision/analyze")
async def api_vision_analyze(image_b64: str = "", question: str = ""):
    result = await vision_analyze(image_b64, question)
    return {"analysis": result}


# 静态前端 — 放在最后避免拦截 API
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
FRONTEND = Path(__file__).parent / "dist"
app.mount("/assets", StaticFiles(directory=FRONTEND / "assets"), name="assets")

@app.get("/{full_path:path}")
async def serve_frontend(full_path: str = ""):
    fp = FRONTEND / (full_path or "index.html")
    if fp.is_file():
        resp = FileResponse(fp)
        resp.headers["Cache-Control"] = "no-cache"
        return resp
    resp = FileResponse(FRONTEND / "index.html")
    resp.headers["Cache-Control"] = "no-cache"
    return resp


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001)
