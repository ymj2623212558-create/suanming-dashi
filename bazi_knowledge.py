"""
八字知识库 — 十神、五行生克、纳音、十二长生、经典断语
"""

# ═══════════ 五行生克 ═══════════
WUXING_SHENG = {
    "木": "火（木生火）", "火": "土（火生土）", "土": "金（土生金）",
    "金": "水（金生水）", "水": "木（水生木）",
}
WUXING_KE = {
    "木": "土（木克土）", "土": "水（土克水）", "水": "火（水克火）",
    "火": "金（火克金）", "金": "木（金克木）",
}

# ═══════════ 天干十神关系 ═══════════
TIANGAN_WUXING = {"甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土",
                  "己": "土", "庚": "金", "辛": "金", "壬": "水", "癸": "水"}
TIANGAN_YINYANG = {"甲": "阳", "乙": "阴", "丙": "阳", "丁": "阴", "戊": "阳",
                   "己": "阴", "庚": "阳", "辛": "阴", "壬": "阳", "癸": "阴"}

def get_shishen(day_gan: str, other_gan: str) -> str:
    """计算十神关系 (other相对day的关系)"""
    dw = TIANGAN_WUXING[day_gan]
    ow = TIANGAN_WUXING[other_gan]
    dy = TIANGAN_YINYANG[day_gan]
    oy = TIANGAN_YINYANG[other_gan]
    same_yin = (dy == oy)
    
    if dw == ow:
        return "比肩" if same_yin else "劫财"
    if WUXING_SHENG[dw] and ow in WUXING_SHENG[dw]:
        return "食神" if same_yin else "伤官"
    if WUXING_KE[dw] and ow in WUXING_KE[dw]:
        return "偏财" if same_yin else "正财"
    # other 生 day
    for k, v in WUXING_SHENG.items():
        if dw in v and k == ow:
            return "偏印" if same_yin else "正印"
    # other 克 day
    for k, v in WUXING_KE.items():
        if dw in v and k == ow:
            return "七杀" if same_yin else "正官"
    return "未知"

SHISHEN_MEANING = {
    "比肩": "兄弟姐妹、朋友、同事、竞争者，代表自我、独立",
    "劫财": "同辈竞争、合伙分歧、破财风险，也代表行动力",
    "食神": "才华表达、口福享受、温和创造力，代表快乐和艺术天赋",
    "伤官": "聪明锐利、叛逆创新、不守常规，也代表口舌是非",
    "正财": "稳定收入、正当财富、勤俭持家，代表妻子(男命)",
    "偏财": "意外之财、投资投机、慷慨大方，代表父亲、情人",
    "正官": "事业官职、规则纪律、名誉地位，代表丈夫(女命)",
    "七杀": "权威压力、竞争挑战、果断魄力，也代表小人是非",
    "正印": "学业文凭、贵人长辈、仁慈宽容，代表母亲",
    "偏印": "特殊才能、偏门学问、孤独思考，也代表继母",
}

# ═══════════ 六十甲子纳音 ═══════════
NAYIN = {
    "甲子": "海中金", "乙丑": "海中金", "丙寅": "炉中火", "丁卯": "炉中火",
    "戊辰": "大林木", "己巳": "大林木", "庚午": "路旁土", "辛未": "路旁土",
    "壬申": "剑锋金", "癸酉": "剑锋金", "甲戌": "山头火", "乙亥": "山头火",
    "丙子": "涧下水", "丁丑": "涧下水", "戊寅": "城头土", "己卯": "城头土",
    "庚辰": "白蜡金", "辛巳": "白蜡金", "壬午": "杨柳木", "癸未": "杨柳木",
    "甲申": "泉中水", "乙酉": "泉中水", "丙戌": "屋上土", "丁亥": "屋上土",
    "戊子": "霹雳火", "己丑": "霹雳火", "庚寅": "松柏木", "辛卯": "松柏木",
    "壬辰": "长流水", "癸巳": "长流水", "甲午": "沙中金", "乙未": "沙中金",
    "丙申": "山下火", "丁酉": "山下火", "戊戌": "平地木", "己亥": "平地木",
    "庚子": "壁上土", "辛丑": "壁上土", "壬寅": "金箔金", "癸卯": "金箔金",
    "甲辰": "覆灯火", "乙巳": "覆灯火", "丙午": "天河水", "丁未": "天河水",
    "戊申": "大驿土", "己酉": "大驿土", "庚戌": "钗钏金", "辛亥": "钗钏金",
    "壬子": "桑柘木", "癸丑": "桑柘木", "甲寅": "大溪水", "乙卯": "大溪水",
    "丙辰": "沙中土", "丁巳": "沙中土", "戊午": "天上火", "己未": "天上火",
    "庚申": "石榴木", "辛酉": "石榴木", "壬戌": "大海水", "癸亥": "大海水",
}

# ═══════════ 十二长生 ═══════════
CHANGSHENG_ORDER = ["长生", "沐浴", "冠带", "临官", "帝旺", "衰", "病", "死", "墓", "绝", "胎", "养"]
CHANGSHENG_START = {"甲": "亥", "乙": "午", "丙": "寅", "丁": "酉", "戊": "寅",
                    "己": "酉", "庚": "巳", "辛": "子", "壬": "申", "癸": "卯"}
DIZHI_ORDER = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

def get_changsheng(gan: str, zhi: str) -> str:
    """返回天干在地支的十二长生状态"""
    start = CHANGSHENG_START.get(gan, "子")
    start_idx = DIZHI_ORDER.index(start)
    zhi_idx = DIZHI_ORDER.index(zhi)
    offset = (zhi_idx - start_idx) % 12
    return CHANGSHENG_ORDER[offset]

CHANGSHENG_MEANING = {
    "长生": "新生萌芽，生命力强，适合开始新事物",
    "沐浴": "桃花阶段，感情丰富，但也容易摇摆",
    "冠带": "成长成熟，受人认可，社交活跃",
    "临官": "事业巅峰，权力强盛，独立自主",
    "帝旺": "最强旺阶段，但物极必反需谨慎",
    "衰": "由盛转衰，需要调整和收敛",
    "病": "状态不佳，需要休养和反思",
    "死": "能量最低点，适合结束和放下",
    "墓": "收藏蓄力，财富入库，也代表保守",
    "绝": "绝处逢生，旧事物结束，新事物待生",
    "胎": "孕育新机，默默准备中",
    "养": "滋养培育，蓄势待发",
}

# ═══════════ 四柱纳音解读 ═══════════
NAYIN_MEANING = {
    "海中金": "深藏不露的贵气，需伯乐发掘",
    "炉中火": "热情如火，适合技术、手艺行业",
    "大林木": "根基深厚，适合长期发展",
    "路旁土": "平凡中见真章，脚踏实地",
    "剑锋金": "锋芒毕露，适合竞争性行业",
    "山头火": "爆发力强，但需持久能源",
    "涧下水": "清流不息，适合文化、教育",
    "城头土": "稳重可靠，适合管理岗位",
    "白蜡金": "精致细腻，适合艺术设计",
    "杨柳木": "柔韧适应力强，但需方向感",
    "泉中水": "源源不绝，适合投资理财",
    "屋上土": "庇护他人，适合服务行业",
    "霹雳火": "爆发型人才，来去都快",
    "松柏木": "坚韧不拔，愈挫愈勇",
    "长流水": "持之以恒，适合学术研究",
    "沙中金": "大器晚成，耐心等待时机",
    "山下火": "温暖和煦，适合教育、医疗",
    "平地木": "平和发展，四平八稳",
    "壁上土": "坚固保守，适合行政后勤",
    "金箔金": "表面光鲜，注重形象",
    "覆灯火": "照亮他人，适合公益、咨询",
    "天河水": "格局宏大，适合宏观管理",
    "大驿土": "奔波劳碌，适合交通、物流",
    "钗钏金": "装饰点缀，适合时尚、娱乐",
    "桑柘木": "实用主义，适合制造业",
    "大溪水": "流动性强，适合贸易、跨国",
    "沙中土": "厚重踏实，适合建筑、地产",
    "天上火": "志向高远，适合科研、航天",
    "石榴木": "硕果累累，适合创业管理",
    "大海水": "包容万象，适合外交、海洋",
}

# ═══════════ 经典断语 (《三命通会》《滴天髓》选) ═══════════
CLASSIC_QUOTES = {
    "木": "木主仁，其性直，其情和。木盛者丰姿秀丽，骨骼修长。",
    "火": "火主礼，其性急，其情恭。火盛者头小脚长，上尖下阔。",
    "土": "土主信，其性重，其情厚。土盛者圆腰廓鼻，眉清目秀。",
    "金": "金主义，其性刚，其情烈。金盛者骨肉相称，面方白净。",
    "水": "水主智，其性聪，其情善。水盛者面黑有采，语言清和。",
}

def build_bazi_knowledge(pillars: dict, day_master: str, day_wuxing: str) -> str:
    """根据八字构建知识库文本"""
    lines = []
    lines.append(f"【日主五行】{day_master}({day_wuxing})")
    
    # 五行生克
    if day_wuxing in WUXING_SHENG:
        lines.append(f"【生克关系】我生{WUXING_SHENG[day_wuxing].split('（')[0]}，我克{WUXING_KE[day_wuxing].split('（')[0]}")
    
    # 四柱纳音
    nayin_list = []
    for key in ["year", "month", "day", "hour"]:
        pillar = pillars.get(key, "")
        if pillar and pillar in NAYIN:
            n = NAYIN[pillar]
            nayin_list.append(f"{key}柱{pillar}:{n}({NAYIN_MEANING.get(n, '')})")
    if nayin_list:
        lines.append(f"【四柱纳音】{'|'.join(nayin_list)}")
    
    # 十神
    if day_master:
        shishen_list = []
        for key in ["year", "month", "hour"]:
            pillar = pillars.get(key, "")
            if pillar and len(pillar) >= 1:
                gan = pillar[0]
                if gan in TIANGAN_WUXING:
                    ss = get_shishen(day_master, gan)
                    shishen_list.append(f"{key}柱十神:{ss}({SHISHEN_MEANING.get(ss,'')})")
        if shishen_list:
            lines.append(f"【十神分析】{'|'.join(shishen_list)}")
    
    # 十二长生
    if day_master:
        for key in ["year", "month", "day", "hour"]:
            pillar = pillars.get(key, "")
            if pillar and len(pillar) >= 2:
                gan = pillar[0]
                zhi = pillar[1]
                cs = get_changsheng(gan, zhi)
                lines.append(f"【{key}柱长生】天干{gan}在地支{zhi}:{cs}({CHANGSHENG_MEANING.get(cs,'')})")
    
    # 经典断语
    if day_wuxing in CLASSIC_QUOTES:
        lines.append(f"【经典参考】{CLASSIC_QUOTES[day_wuxing]}")
    
    return "\n".join(lines)
