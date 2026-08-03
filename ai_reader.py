"""
DeepSeek AI 解读模块
"""
import httpx
import yaml
from pathlib import Path
from bazi_knowledge import SHISHEN_MEANING, CLASSIC_QUOTES

# 读取 Hermes 配置获取 API Key，云端从环境变量读取
import os
def _load_config():
    config_path = Path.home() / "AppData/Local/hermes/config.yaml"
    try:
        with open(config_path) as f:
            config = yaml.safe_load(f)
        for p in config.get("custom_providers", []):
            if isinstance(p, dict) and "dog" in str(p.get("name", "")).lower():
                return p
        return config
    except:
        return {}

cfg = _load_config()
API_BASE = os.environ.get("API_BASE") or cfg.get("base_url", "https://api.dogrouter.ai/v1")
API_KEY = os.environ.get("API_KEY") or cfg.get("api_key", "")
MODEL = os.environ.get("API_MODEL") or cfg.get("model", "deepseek-v4-pro")

# ═══════ 图像生成 ═══════
async def generate_image(prompt: str, model: str = "gpt-image-2") -> dict:
    """AI 生成图像，返回 {url}"""
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(
            f"{API_BASE}/images/generations",
            headers={"Authorization": f"Bearer {API_KEY}"},
            json={"model": model, "prompt": prompt, "n": 1, "size": "1024x1024"},
        )
        data = resp.json()
        if "data" in data:
            return {"url": data["data"][0].get("url", "")}
        return {"error": str(data)}

# ═══════ 视觉分析 ═══════
async def vision_analyze(image_b64: str, question: str, model: str = "gemini-3-flash-preview") -> str:
    """用视觉模型分析图片"""
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{API_BASE}/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}"},
            json={
                "model": model,
                "messages": [{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": question},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_b64}"}},
                    ],
                }],
                "max_tokens": 800,
            },
        )
        data = resp.json()
        return data["choices"][0]["message"]["content"]

SYSTEM_PROMPT = "你是一位占卜解读者，用温和长者的口吻做白话解读。按三段结构写，用【】做标题：\n\n【你现在的处境】\n全面分析当前状态，不限字数，讲透为止，语气自然。\n\n【给你的建议】\n用数字序号（1. 2. 3.）罗列具体建议，不限条数，举例说明。\n\n【接下来的走向】\n全面预测趋势，不限篇幅，给出时间范围。\n\n禁止事项：\n- 绝对不要使用星号（*）或任何 Markdown 符号\n- 绝对不要使用加粗、斜体等格式标记\n- 建议只用纯数字序号 1. 2. 3.，不要任何装饰"


async def ai_interpret(prompt: str, apikey: str = "", apibase: str = "", apimodel: str = "") -> str:
    """调用 AI 进行解读，支持自定义 API 配置"""
    base = apibase or API_BASE
    key = apikey or API_KEY
    model = apimodel or MODEL
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{base}/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.8,
                "max_tokens": 2000,
            },
        )
        data = resp.json()
        return data["choices"][0]["message"]["content"]


async def ai_interpret_stream(prompt: str, apikey: str = "", apibase: str = "", apimodel: str = ""):
    """流式 AI 解读 — SSE 逐字输出"""
    base = apibase or API_BASE
    key = apikey or API_KEY
    model = apimodel or MODEL
    async with httpx.AsyncClient(timeout=60) as client:
        async with client.stream(
            "POST", f"{base}/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.8,
                "max_tokens": 2000,
                "stream": True,
            },
        ) as resp:
            async for line in resp.aiter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    if data == "[DONE]":
                        break
                    import json
                    try:
                        chunk = json.loads(data)
                        delta = chunk["choices"][0]["delta"]
                        content = delta.get("content", "")
                        if content:
                            yield content
                    except:
                        pass


def build_chouqian_prompt(qian: dict) -> str:
    # 名签典故
    QIAN_STORIES = {
        1: "此签传说与唐代狄仁杰相关，他早年困顿但终成大器。",
        5: "此签出自晋代嵇康的典故——他才华超群如鹤立鸡群，后虽被诬陷致死，但名声千古。",
        9: "此签源于姜子牙渭水垂钓遇周文王的故事，龙虎相随喻君臣际会。",
        19: "此签典出武则天称帝——日轮当午，女性登上权力顶峰。",
        32: "此签喻唐太宗贞观之治，龙飞天上降甘霖，万国来朝。",
        42: "传说中的大吉之签，有宋太祖赵匡胤陈桥兵变、黄袍加身的寓意。",
        63: "此签源自陶渊明《桃花源记》，所求已在眼前，身在桃源不自知。",
        89: "此签是百签之首的大吉签，相传与庄子《逍遥游》鲲鹏化鸟的意境相通。",
        100: "百签之末，圆满之签。传说求此签者万事可成，源自观音菩萨普度众生的愿力。",
    }
    story = QIAN_STORIES.get(qian['number'], '')
    story_line = f"\n历史典故：{story}" if story else ""
    return f"""请为以下观音灵签做白话解读：

签号：第{qian['number']}签
吉凶：{qian['ji_xiong']}
签诗：{qian['poem']}
签文：{qian['interpret']}{story_line}
求签者的心愿：{qian.get('wish', '未说明')}

请用三段式【】格式解读。结合签文、典故和心愿，给出全面的白话分析。不限字数。建议用数字序号。"""


def build_tarot_prompt(cards: list, question: str) -> str:
    card_text = "\n".join([
        f"- {c['position']}：{c['name']}（{'逆位' if c['reversed'] else '正位'}，元素{c['element']}）—{c['meaning']}"
        for c in cards
    ])
    # 元素生克关系
    element_interact = {
        "火": "火生土、火克金、木生火、水克火",
        "水": "水生木、水克火、金生水、土克水",
        "风": "风(同木)生火、风克土、水生风、金克风",
        "土": "土生金、土克水、火生土、木克土",
    }
    elements_seen = list(set(c['element'] for c in cards))
    interact_text = ""
    if len(elements_seen) >= 2:
        interact_text = "元素互动提示：\n" + "\n".join(f"  {e}：{element_interact.get(e,'')}" for e in elements_seen if e in element_interact)
    return f"""请为以下塔罗占卜做解读：

牌阵：{len(cards)}张牌
问题：{question or '未说明'}

牌面：
{card_text}

{interact_text}

请用三段式【】格式解读。结合牌面位置、正逆位含义和元素关系，给出全面的白话分析。不限字数。建议用数字序号。"""


def build_meihua_prompt(data: dict) -> str:
    from gua_library import GUA_LIBRARY
    gua = GUA_LIBRARY.get(data['gua_number'], {})
    gua_name = gua.get('name', f"第{data['gua_number']}卦")
    judgment = gua.get('judgment', '')
    summary = gua.get('summary', '')
    lines = gua.get('lines', [])
    cl = int(data.get('changing_line', 0))
    changing_line_text = lines[cl-1] if 1 <= cl <= len(lines) else ""

    # 互卦
    hu_gua = GUA_LIBRARY.get(data.get('hu_gua_number', 0), {})
    hu_name = data.get('hu_gua', hu_gua.get('name', '?'))
    hu_summary = hu_gua.get('summary', '')
    # 变卦
    bian_gua = GUA_LIBRARY.get(data.get('bian_gua_number', 0), {})
    bian_name = data.get('bian_gua', bian_gua.get('name', '?'))
    bian_summary = bian_gua.get('summary', '')

    return f"""请为以下梅花易数卦象做解读：

起卦数字：{data['numbers']}
上卦：{data['upper_gua']}  下卦：{data['lower_gua']}

■ 本卦：{gua_name}（第{data['gua_number']}卦）
卦辞原文：{judgment}
动爻（第{cl}爻）爻辞：{changing_line_text}
卦义：{summary}

■ 互卦（过程）：{hu_name}
互卦卦义：{hu_summary}

■ 变卦（结果）：{bian_name}
变卦卦义：{bian_summary}

体卦：{data['ti_gua']}  用卦：{data['yong_gua']}

请用三段式【】格式解读。结合本卦、互卦、变卦和体用关系，给出全面的白话分析。不限字数。建议用数字序号。"""


# ═══════ 八字十神含义库 ═══════
SHISHEN_MEANING = {
    "比肩": "与日主同五行同阴阳，代表兄弟姐妹、朋友、同事、竞争。旺则人缘好有助力，弱则竞争压力大。",
    "劫财": "与日主同五行异阴阳，代表同辈竞争、合作、分财。旺则讲义气但易破财，弱则孤军奋战。",
    "食神": "日主所生、同阴阳，代表才华、口福、享乐、创造力。旺则聪明有才艺，弱则表达困难。",
    "伤官": "日主所生、异阴阳，代表才华外露、叛逆、创新。旺则才华横溢但易得罪人，弱则创意不足。",
    "正财": "日主所克、异阴阳，代表正当收入、固定工资、妻子。旺则财运稳定，弱则收入微薄。",
    "偏财": "日主所克、同阴阳，代表意外之财、投资、父亲。旺则善理财有横财，弱则财运不稳。",
    "正官": "克日主、异阴阳，代表纪律、权威、事业、丈夫。旺则事业有成有领导力，弱则缺乏约束。",
    "七杀": "克日主、同阴阳，代表压力、挑战、权势、小人。旺则有魄力能掌权，弱则受压受制。",
    "正印": "生日主、异阴阳，代表学识、贵人、母亲、庇护。旺则学业有成贵人相助，弱则缺乏支持。",
    "偏印": "生日主、同阴阳，代表特殊才能、玄学、继母。旺则领悟力强但孤僻，弱则学艺不精。",
    "日主": "命主自身，八字核心。需要看旺衰强弱来判断喜忌。",
}

DAYUN_MEANING = """大运是每十年一换的人生阶段运势，与命局配合决定吉凶：
- 大运天干地支五行与日主相生相助 → 十年顺遂
- 大运天干地支五行克日主 → 此阶段多挑战
- 大运与命局形成三合六合 → 人际和谐
- 大运与命局相冲相刑 → 此阶段多变动"""

def build_bazi_prompt(data: dict) -> str:
    pillars = data['pillars']
    shishen = data.get('shishen', {})
    dayun = data.get('dayun', [])
    start_age = data.get('dayun_start_age', 0)
    nayin = data.get('nayin', {})
    changsheng = data.get('changsheng', {})

    # 十神
    ss_lines = []
    for pk in ["年", "月", "日", "时"]:
        ss = shishen.get(pk, "?")
        meaning = SHISHEN_MEANING.get(ss, "")
        ss_lines.append(f"  {pk}柱十神：{ss} — {meaning}")
    ss_text = '\n'.join(ss_lines) if ss_lines else '  （未计算）'

    # 纳音
    ny_lines = []
    for pk in ["年柱", "月柱", "日柱", "时柱"]:
        n = nayin.get(pk, "")
        if n:
            ny_lines.append(f"  {pk}纳音：{n}")
    ny_text = '\n'.join(ny_lines) if ny_lines else ''

    # 十二长生
    cs_lines = []
    for pk in ["年柱", "月柱", "日柱", "时柱"]:
        c = changsheng.get(pk, "")
        if c:
            cs_lines.append(f"  {pk}长生：{c}")
    cs_text = '\n'.join(cs_lines) if cs_lines else ''

    # 大运
    dy_parts = []
    for i, dy in enumerate(dayun):
        age_from = start_age + i * 10
        dy_parts.append(f"{dy}（{age_from}~{age_from+9}岁）")
    dy_text = ' → '.join(dy_parts) if dy_parts else '（未计算）'

    # 经典断语
    classic = CLASSIC_QUOTES.get(data.get('day_master_wuxing', ''), '')

    ny_block = f'纳音五行：\n{ny_text}' if ny_text else ''
    cs_block = f'十二长生：\n{cs_text}' if cs_text else ''
    classic_block = f'经典参考：{classic}' if classic else ''
    return f"""请为以下八字命盘做解读：

出生：{data['birth']}（{'男' if data['gender']=='male' else '女'}）
四柱：年{pillars['year']} 月{pillars['month']} 日{pillars['day']} 时{pillars['hour']}
日主：{data['day_master']}（{data['day_master_wuxing']}命）
旺衰：{data.get('wang_ruo','?')}
用神（有利五行）：{'、'.join(data.get('yong_shen',[])) or '未计算'}
忌神（避开五行）：{'、'.join(data.get('ji_shen',[])) or '未计算'}
五行分布：{data['wuxing_map']}

十神分析：
{ss_text}
{ny_block}
{cs_block}
{classic_block}

大运（{start_age}岁起运）：
{dy_text}

请用三段式【】格式解读。结合十神、纳音、五行生克给出全面分析。不限字数。建议用数字序号。"""
