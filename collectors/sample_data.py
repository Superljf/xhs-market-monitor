"""Generate local demo notes for refresh — no network, no scraping."""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from typing import Any

from collectors.merge import TZ

# Seed pool: longer, more precise summaries for local demo only.
POOL: list[dict[str, Any]] = [
    {
        "title": "突发大跳水，洗盘还是变盘？",
        "topics": ["A股"],
        "sentiment": "观望",
        "summary": "视频帖。把当日急跌写成「洗盘还是变盘」两种路径，并给出观察位与下周验证点；作者倾向先不急着下结论，等量能和结构一起确认。",
    },
    {
        "title": "全球股市跳水，又咋了",
        "topics": ["美股/外盘"],
        "sentiment": "观望",
        "summary": "把行情放进全球风险偏好回落的框架：外盘科技成长先杀估值，再讨论对 A 股映射盘与隔夜情绪的传导，正文偏解释而非喊单。",
    },
    {
        "title": "反弹或已结束",
        "topics": ["A股", "美股/外盘"],
        "sentiment": "观望",
        "summary": "认为今年多类资产回撤已深，标题偏空但正文更像「耐心等均值回归」。评论区有人反驳只是中场休息，作者未给出明确加仓触发条件。",
    },
    {
        "title": "3580 是这波反弹的生死线",
        "topics": ["A股"],
        "sentiment": "观望",
        "summary": "把关键整数位写成反弹强弱分界：守住则还有修复时间，失守则节奏会加快。对下一交易日给出多路径预案，策略侧明确写观望、控制仓位。",
    },
    {
        "title": "放量超5000股下跌！谁在护盘",
        "topics": ["A股", "美股/外盘"],
        "sentiment": "偏空",
        "summary": "复盘放量普跌：成长赛道跌幅居前，白酒、银行等防御板块相对抗跌。作者把主因写成海外 AI/科技利空外溢，并提醒护盘不等于趋势反转。",
    },
    {
        "title": "本人继续满仓，技术线未见减仓信号",
        "topics": ["A股"],
        "sentiment": "偏多",
        "summary": "把自己仓位写成继续满仓，理由是技术线尚未出现减仓信号，把回撤看成良性回踩；同时强调「禁止新开仓」，只适用于已持仓者，不鼓励追高。",
    },
    {
        "title": "成长赛道杀跌，资金扎堆防御",
        "topics": ["A股"],
        "sentiment": "偏空",
        "summary": "描述资金从高波动成长切向红利、银行等防御方向，认为短期是风险偏好下降而非单一板块故事。建议降低成长敞口，先看防御能否持续接力。",
    },
    {
        "title": "下周一收红？我先半仓过",
        "topics": ["A股"],
        "sentiment": "观望",
        "summary": "不参与「周一必红」情绪讨论，用半仓换睡眠质量。作者把重点放在仓位纪律：方向不确定时，先活着比猜对开盘更重要。",
    },
    {
        "title": "北向再流出，别急着抄底",
        "topics": ["A股", "流动性"],
        "sentiment": "偏空",
        "summary": "强调北向连续净流出阶段，左侧抄底胜率偏低。给出可执行条件：等放量止跌、跌势收敛后再谈，而不是按点位盲目接飞刀。",
    },
    {
        "title": "红利低波还能继续拿吗",
        "topics": ["A股"],
        "sentiment": "中性",
        "summary": "在高波动环境下把红利低波当防守底仓：回撤通常小于成长组合，但弹性也弱。结论是「可以拿、别指望它带飞」，适合降低组合波动而不是进攻。",
    },
    {
        "title": "创业板跌破关键均线后的三种剧本",
        "topics": ["A股"],
        "sentiment": "观望",
        "summary": "拆成反抽确认、阴跌消耗、失守后加速三种路径，并说明各自观察指标（量能、涨跌家数、龙头能否收回）。作者自己更警惕反抽失败。",
    },
    {
        "title": "白酒护盘说明资金还在场内",
        "topics": ["A股"],
        "sentiment": "偏多",
        "summary": "把白酒抗跌解读为存量资金切换，而非增量大举入场。对持仓含义更偏防守：场内资金没走光，但进攻性机会仍要等风险偏好回升。",
    },
    {
        "title": "两市成交掉阈值就危险",
        "topics": ["A股", "流动性"],
        "sentiment": "偏空",
        "summary": "用成交额阈值衡量情绪温度：跌破后反弹往往缩量、持续性差。作者建议把「量能是否重新站上阈值」当作加减仓的辅助条件。",
    },
    {
        "title": "半导体还会不会二次探底",
        "topics": ["A股", "美股/外盘"],
        "sentiment": "偏空",
        "summary": "结合外盘芯片股波动，讨论国内半导体是否还有二次探底。关键观察：龙头是否止跌放量、外盘映射是否收敛；在此之前偏防守、少做抢反弹。",
    },
    {
        "title": "别把洗盘当反转",
        "topics": ["A股"],
        "sentiment": "观望",
        "summary": "提醒急跌后的第一根反抽常被误认作反转。给出确认清单：前低是否抬高、量能是否配合、板块扩散是否出现；未满足前维持轻仓观望。",
    },
    {
        "title": "我加了一成底仓，赌政策托底",
        "topics": ["A股", "流动性"],
        "sentiment": "偏多",
        "summary": "小幅加仓防御品种，逻辑是政策托底预期而非追逐成长主题。作者写明仓位上限与止损思路，强调这是底仓试探，不是梭哈反弹。",
    },
    {
        "title": "纳指期货跳水，周一 A 股承压",
        "topics": ["美股/外盘", "A股"],
        "sentiment": "偏空",
        "summary": "跟踪隔夜纳指期货走弱，预计开盘风险偏好受压，成长与映射方向先回避。建议周一先看低开幅度和回流板块，再决定是否回补仓位。",
    },
    {
        "title": "英伟达财报前别追高",
        "topics": ["美股/外盘"],
        "sentiment": "观望",
        "summary": "财报窗口波动通常放大，短线追高赔率变差。作者建议等财报与指引落地，再看产业链映射是否出现「利空出尽」式修复。",
    },
    {
        "title": "美元走强，新兴市场一起难受",
        "topics": ["美股/外盘"],
        "sentiment": "偏空",
        "summary": "把美元指数上行与新兴市场承压放在同一宏观框架，解释风险资产同步回撤的原因。对交易含义：外盘偏弱阶段降低新兴市场相关敞口。",
    },
    {
        "title": "美债收益率回落，风险资产喘口气？",
        "topics": ["美股/外盘", "债市/国债"],
        "sentiment": "观望",
        "summary": "若美债收益率继续回落，风险资产或有喘息，但要区分是「宽松交易」还是「衰退定价」。作者建议先观察信用利差与股市量能是否同步改善。",
    },
    {
        "title": "黄金又走强，避险情绪上来了",
        "topics": ["美股/外盘", "流动性"],
        "sentiment": "偏空",
        "summary": "黄金走强被写成避险升温信号，与股市风险偏好下降同向。含义是：资金更愿意支付保险，而不是进攻权益；权益侧宜降杠杆、控回撤。",
    },
    {
        "title": "VIX 抬升，别和波动硬刚",
        "topics": ["美股/外盘"],
        "sentiment": "偏空",
        "summary": "VIX 抬升阶段建议降低杠杆、缩短持仓周期、减少方向性重仓。重点不是预测顶底，而是先把组合波动压到自己能睡得着的水平。",
    },
    {
        "title": "港股科技今晚也弱",
        "topics": ["美股/外盘", "A股"],
        "sentiment": "偏空",
        "summary": "隔夜美股科技偏弱时，港股科技与 A 股映射股容易跟跌。作者建议下调次日弹性预期，避免在弱映射里做隔夜博弈。",
    },
    {
        "title": "短债基金继续定投中",
        "topics": ["债市/国债", "流动性"],
        "sentiment": "偏多",
        "summary": "在波动市把短债当现金管理替代：目标是稳定与流动性，不是博资本利得。作者保留应急现金，并把定投节奏写清楚，避免一把买在回撤中段。",
    },
    {
        "title": "30 年国债波动太大，普通人慎碰",
        "topics": ["债市/国债"],
        "sentiment": "偏空",
        "summary": "提醒长久期利率债在利率上行或预期反复时，回撤可接近权益体验。不适合把「国债」简单等同稳健；普通人更适合缩短久期或选短债工具。",
    },
    {
        "title": "信用债修复需要时间",
        "topics": ["债市/国债", "流动性"],
        "sentiment": "观望",
        "summary": "信用债修复通常慢于利率债，尤其在赎回负反馈未结束时。建议分批、看利差收敛与净赎回是否缓和，而不是按「跌多了就该涨」一把梭。",
    },
    {
        "title": "纯债不等于保本：债基回撤复盘",
        "topics": ["债市/国债", "流动性"],
        "sentiment": "偏空",
        "summary": "复盘债基回撤与赎回负反馈链条，强调净值化产品可以亏。结论：纯债可作组合一部分，但不能当存款；要匹配久期、信用下沉与可承受回撤。",
    },
    {
        "title": "关口遇阻，利率债震荡",
        "topics": ["债市/国债", "流动性"],
        "sentiment": "观望",
        "summary": "记录长端利率在关键关口附近拉锯：资金面未必紧，但上行阻力明显。作者建议久期与自己的持有期匹配，震荡市少做 aggresive 拉长久期。",
    },
    {
        "title": "理财净值修复比债市慢",
        "topics": ["债市/国债", "流动性"],
        "sentiment": "观望",
        "summary": "解释为何理财净值修复往往慢于债市本身：估值方法、资产下沉、赎回节奏都会拖慢。对持有者更重要的是预期管理，而不是天天盯盘比价。",
    },
    {
        "title": "从股市到债市，现金为王还没结束",
        "topics": ["A股", "债市/国债", "流动性"],
        "sentiment": "偏空",
        "summary": "把股市调整与债市波动放在同一风险偏好框架，认为「现金为王」阶段尚未结束。配置上偏防御：提高现金/短债，降低权益与长久期信用。",
    },
    {
        "title": "中国国债 vs 美国国债利差在说什么",
        "topics": ["债市/国债"],
        "sentiment": "中性",
        "summary": "讨论中美国债利差背后的货币与经济逻辑差异，不是储蓄国债攻略文。作者强调别用单一利差叙事做交易，要结合各自通胀与政策路径。",
    },
    {
        "title": "国债逆回购利率掉下去了",
        "topics": ["债市/国债", "流动性"],
        "sentiment": "中性",
        "summary": "记录逆回购利率回落，说明短期资金面并不紧；但股市仍弱，说明问题在风险偏好而非「没钱」。交易上不要把资金宽松直接等同于股市见底。",
    },
    {
        "title": "可转债跟跌比跟涨快",
        "topics": ["债市/国债", "A股"],
        "sentiment": "偏空",
        "summary": "本轮转债表现出「跟跌迅速、反弹犹豫」，说明股债跷跷板不会自动生效。对转债仓位建议降低弹性预期，先看正股是否止跌。",
    },
    {
        "title": "地方债供给高峰来了怎么办",
        "topics": ["债市/国债"],
        "sentiment": "观望",
        "summary": "关注供给高峰对长端利率的阶段性压制。应对：缩短久期、分批买入、或转向短端更稳的品种，避免在供给窗口一把拉满长久期。",
    },
    {
        "title": "货基收益又下去了，闲钱去哪",
        "topics": ["债市/国债", "流动性"],
        "sentiment": "中性",
        "summary": "货基收益走低后，作者把部分闲钱挪到短债，同时保留应急现金。重点是分层：随时要用的钱别下沉，可放 1–3 个月的钱再谈增厚收益。",
    },
    {
        "title": "资金面不紧，为何股市还是弱",
        "topics": ["流动性", "A股", "债市/国债"],
        "sentiment": "观望",
        "summary": "拆开「宽货币」与「风险偏好」：资金面宽松只能说明银行间不缺钱，不代表股市愿意加风险。作者把股市弱归因于盈利预期与情绪，而非单纯流动性。",
    },
    {
        "title": "融资余额下降，杠杆资金在撤退",
        "topics": ["流动性", "A股"],
        "sentiment": "偏空",
        "summary": "把融资余额回落写成杠杆资金撤退的证据，通常对应短线风险偏好降温。含义是反弹更依赖存量博弈，进攻性行情的持续性要打折。",
    },
    {
        "title": "ETF 净赎回说明什么",
        "topics": ["流动性", "A股"],
        "sentiment": "偏空",
        "summary": "宽基 ETF 净赎回增加，解释为渠道与散户在降风险敞口。被动资金流出时，指数修复往往更慢，适合降低「很快 V 反」的预期。",
    },
    {
        "title": "宽货币到宽信用还有距离",
        "topics": ["流动性", "A股"],
        "sentiment": "观望",
        "summary": "认为宽货币尚未顺畅传导到宽信用，企业融资与风险偏好仍偏弱。因此权益行情很难单靠流动性驱动，需要更多信用与基本面信号。",
    },
    {
        "title": "股票仓降到 30%，债和现金补上",
        "topics": ["流动性", "A股", "债市/国债"],
        "sentiment": "观望",
        "summary": "家庭资产再平衡案例：权益降到约 30%，用短债与现金补位，目标是把组合回撤压下来。作者强调这是风险预算管理，不是对点位的精确预测。",
    },
    {
        "title": "指数基金定投先不停",
        "topics": ["A股"],
        "sentiment": "偏多",
        "summary": "长期定投者不因单周波动停扣，同时承认账面回撤难受。建议把定投与「短线仓」分开：长钱按计划执行，短线仓才用规则做择时。",
    },
    {
        "title": "储蓄国债额度刷得很快",
        "topics": ["债市/国债"],
        "sentiment": "偏多",
        "summary": "记录抢购体验，讨论利率下行后居民对稳健资产的配置需求仍强。提醒关注发行规则与额度节奏，别把「抢得到」误当成高收益机会。",
    },
    {
        "title": "债市朋友圈全是赎回截图",
        "topics": ["债市/国债", "流动性"],
        "sentiment": "偏空",
        "summary": "社交平台赎回截图增多，本身会强化负反馈预期，进而影响净值与情绪。作者建议减少被截图情绪带着走，回到产品风险等级与久期匹配。",
    },
    {
        "title": "美联储议息前少做方向单",
        "topics": ["美股/外盘"],
        "sentiment": "观望",
        "summary": "议息等事件窗口波动不可测，方向单赔率变差。建议提前降杠杆、缩小敞口，等声明与点阵图落地后再决定是否回补风险仓。",
    },
    {
        "title": "周末别焦虑，先写风险清单",
        "topics": ["A股"],
        "sentiment": "中性",
        "summary": "建议把外盘、持仓弱点、最坏情形与应对动作写成清单，用流程替代反复刷盘。目标不是预测周一，而是让临盘动作事先想清楚。",
    },
    {
        "title": "如果周一低开，我的应对规则",
        "topics": ["A股"],
        "sentiment": "观望",
        "summary": "预设规则：低开不追、跌破关键位减仓、反抽不过前高继续降风险。把情绪决策改成条件触发，减少开盘半小时的慌乱操作。",
    },
    {
        "title": "新能源链条还在去库存",
        "topics": ["A股"],
        "sentiment": "偏空",
        "summary": "认为中游去库存尚未结束，反弹更多是交易性机会。观察订单、库存与价格能否企稳；未确认前减少「产业链反转」式重仓。",
    },
    {
        "title": "医药防守属性回来了吗",
        "topics": ["A股"],
        "sentiment": "观望",
        "summary": "部分医药标的抗跌，但内部盈利与政策敏感度分化大。不能把「医药」一刀切看多，需区分真防守与主题交易，仓位上宜精选而非板块梭哈。",
    },
    {
        "title": "AI 主题退潮，先挤估值水分",
        "topics": ["A股", "美股/外盘"],
        "sentiment": "偏空",
        "summary": "主题退潮期优先看订单、现金流与指引兑现，而不是叙事。估值挤压阶段波动大，适合降低主题仓、提高对业绩能见度的要求。",
    },
    {
        "title": "高股息组合周报：回撤可控",
        "topics": ["A股"],
        "sentiment": "偏多",
        "summary": "展示高股息组合周度回撤仍小于成长组合，继续作为底仓配置。同时提醒：防守有效不等于能对冲所有系统性下跌，仍要保留现金缓冲。",
    },
]

AUTHORS = [
    "南城复盘手",
    "小鹿看盘",
    "仓位管理课",
    "慢慢变富日记",
    "量能派老李",
    "外盘联动笔记",
    "固收小课堂",
    "家庭资产配置",
    "规则化交易",
    "长钱计划",
    "利率观察室",
    "被动资金观察",
    "打工人炒股手记",
    "宏观小透明",
    "定投实验员",
]


def _summary_by_title() -> dict[str, str]:
    return {item["title"]: item["summary"] for item in POOL}


def enrich_notes(notes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Upgrade short summaries in existing notes when title matches the pool."""
    mapping = _summary_by_title()
    out: list[dict[str, Any]] = []
    for note in notes:
        item = dict(note)
        title = str(item.get("title") or "")
        summary = str(item.get("summary") or "")
        richer = mapping.get(title)
        if richer and (len(summary) < 40 or summary == richer[: len(summary)]):
            item["summary"] = richer
        if not (item.get("url") or "").strip() and item.get("id"):
            item["url"] = f"https://www.xiaohongshu.com/explore/{item['id']}"
        out.append(item)
    return out


def generate_notes(count: int = 15) -> list[dict[str, Any]]:
    """Create a new batch of demo notes (unique ids). Caller appends to existing data."""
    rng = random.Random()
    now = datetime.now(TZ)
    picked = [dict(rng.choice(POOL)) for _ in range(max(1, count))]

    notes: list[dict[str, Any]] = []
    for i, base in enumerate(picked):
        published = now - timedelta(minutes=rng.randint(0, 180))
        note_id = f"demo{now.strftime('%Y%m%d%H%M%S')}{i:03d}{rng.randint(1000, 9999)}"
        sentiment = base["sentiment"]
        if rng.random() < 0.12:
            sentiment = rng.choice(["观望", "偏空", "偏多", "中性"])
        notes.append(
            {
                "id": note_id,
                "title": base["title"],
                "author": rng.choice(AUTHORS),
                "account_type": "个人",
                "published": published.strftime("%Y-%m-%d %H:%M"),
                "likes": int(rng.randint(0, 40) + rng.paretovariate(1.4) * 8),
                "summary": base["summary"],
                "url": f"https://www.xiaohongshu.com/explore/{note_id}",
                "topics": list(base["topics"]),
                "sentiment": sentiment,
                "source": "本地样板追加",
            }
        )
    notes.sort(key=lambda n: n["published"], reverse=True)
    return notes
