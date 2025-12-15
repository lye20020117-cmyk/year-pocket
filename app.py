import streamlit as st
from openai import OpenAI
import time
import random
from datetime import datetime
import json
import os

# --- 1. 全局配置 ---
st.set_page_config(
    page_title="叶儿灵感口袋", 
    page_icon="🎒", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. 核心：数据持久化系统 (新功能) ---
DATA_FILE = "pocket_data.json"

# 默认的初始语料
DEFAULT_KNOWLEDGE_BASE = [
    """
    范文1（乌冬面·神仙吃法）：
    (开场) 乌冬面神仙吃法！糯叽叽的超Q弹！
    (变装) 浓郁的想跳舞~ (穿企鹅服跳舞)
    (展示) 你们看这个大不大？放入辣椒酱，铺满乌冬面。
    (试吃) 碳水加碳水的快乐谁懂啊！这种中国汉堡你们爱吃吗？馋暴了！
    """,
    """
    范文2（各省吃酸·民族风）：
    (开场) 听说各省人吃酸？广西代表队申请出战！
    (变装) (秒切壮族服饰) 酸嘢！酸酸辣辣，回味无qiong~
    (动作) 蘸水蘸鞋底都好吃！爆汁牛肉丸，一口下去，绝绝子！
    """,
    """
    范文4（折耳根·剧情反转神作）：
    (开场) 云贵川人的仙品：折耳根。呕...好难吃啊！到底谁发明的？
    (小剧场反转·红军长征) 瓜娃子这是救命稻草！红军长征饿得走不动，为了胜利，吃野草！味如嚼蜡...
    (反转升华) 诶？那这个白色根茎呢？为了国家...吃！有水分，有鱼味... 好吃！
    (科普回归) 它是鱼腥草，清热解毒。虽然外地人说是“地狱之菜”，但凉拌加蒜末辣椒油，它是我们的宝贝！
    """,
    """
    范文5（番茄/西红柿·科普测评向）：
    (开场提问) 这到底叫番茄还是西红柿？冷知识：明朝人觉得它有毒，傻子才吃！
    (科普转场) 以前拿来当盆栽，现在成了我们的国民神菜！特别是新疆的阳光番茄，酸甜浓郁，滋味鲜~
    (产品展示) 噔噔！柠檬红酸汤vs黄番茄百香果！每袋都有一颗阳光番茄哦。
    (试吃) 哇！这个秘制宽面，吸满了汤汁... (大口吸入) 酸辣清爽得够劲！好吃到跺脚！
    (结尾) 汤头浓郁果香四溢，发明这个的人一定是天才！叉烧肉也好香... 你们管它叫什么？评论区打架！
    """
]

def load_data():
    """从本地文件加载数据"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"history": [], "knowledge": DEFAULT_KNOWLEDGE_BASE}
    else:
        return {"history": [], "knowledge": DEFAULT_KNOWLEDGE_BASE}

def save_data():
    """保存当前 Session 到本地文件"""
    data = {
        "history": st.session_state.history,
        "knowledge": st.session_state.knowledge
    }
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# --- 3. 初始化 Session State ---
if 'history' not in st.session_state or 'knowledge' not in st.session_state:
    loaded_data = load_data()
    st.session_state.history = loaded_data['history']
    st.session_state.knowledge = loaded_data['knowledge']

# --- 4. AI 大脑双核驱动 ---

# 核心 A：写脚本
def generate_script(client, hotspot, keywords, temperature, examples):
    selected_examples = random.sample(examples, min(2, len(examples)))
    examples_text = "\n\n".join(selected_examples)
    
    system_prompt = f"""
    你是一个精通“南宁普通话”的抖音爆款编剧，专为博主“琪怪儿”服务。
    【核心风格】
    1. 极度夸张：表情、动作、食材都要夸张。
    2. 南普口音：把“穷”读成“qiong~”，常用词：绝绝子、糯叽叽、好香wu~、天才！
    3. 结构灵活：参考范文库，灵活运用“科普反转”、“变装卡点”或“巨大化制作”等手法。
    
    【参考范文库】：
    {examples_text}
    """
    
    user_prompt = f"""
    【命题作文】
    热点主题：{hotspot}
    核心梗/关键词：{keywords}
    
    【脚本要求】
    1. 结构：黄金3秒开场(必须抓人/提问) -> 科普/剧情/变装 -> 沉浸式试吃 -> 结尾互动。
    2. 必须把这个热点强行和“吃”或“变装”结合。
    3. 严格输出 Markdown 表格（列名：时间 | 画面/动作 | 南普台词 | 备注）。
    """
    
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
        temperature=temperature, stream=False
    )
    return response.choices[0].message.content

# 核心 B：做策划
def generate_plan(client, topic, goal):
    system_prompt = """
    你现在是抖音千万级账号的“内容总监”。
    任务：根据用户提供的主题，策划一份《爆款选题简报》。
    
    【策划逻辑】
    1. 必须基于“琪怪儿”的人设：古灵精怪、南普口音、变装达人、吃货。
    2. 你的任务不是写台词，而是找“角度”和“参考”。
    3. 由于你不能上网，你需要根据经验，推荐用户去抖音搜索什么关键词来找参考视频。
    """
    
    user_prompt = f"""
    【策划主题】：{topic}
    【预期数据目标】：{goal}
    
    请输出一份 Markdown 格式的策划案，包含两部分：
    
    第一部分：选题综述
    - 视频核心亮点：(用一句话概括，要夸张)
    - 核心情绪/共鸣点：(例如：怀旧、猎奇、地域差异)
    
    第二部分：3个推荐的爆款方向 (表格形式)
    表格列名：
    1. 方向名称 (如：浙江年糕篇)
    2. 痛点/槽点描述 (为什么要拍这个？有什么戏剧冲突？)
    3. 视觉建议 (琪怪儿穿什么？道具要多大？)
    4. 🔍 建议团队搜索词 (给出具体的搜索关键词，方便团队去找参考视频)
    """
    
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
        temperature=1.2, stream=False
    )
    return response.choices[0].message.content

# --- 5. 界面布局 (UI V4.1) ---
st.title("🎒 叶儿灵感口袋")
st.caption("全链路创作系统 | V4.1 永久记忆版 💾")
st.markdown("---")

# 侧边栏
with st.sidebar:
    st.header("🎛️ 控制面板")
    api_key = st.text_input("DeepSeek API Key", type="password")
    
    # 核心开关
    st.markdown("### 🛠️ 选择工作模式")
    mode = st.radio("Mode", ["📋 选题策划模式", "🎬 爆款脚本模式"], label_visibility="collapsed")
    
    st.markdown("---")
    if mode == "🎬 爆款脚本模式":
        st.subheader("🎨 脚本风格")
        creativity = st.slider("疯癫指数", 0.5, 1.8, 1.3, 0.1)
    
    # 历史记录 (带删除功能)
    st.markdown("---")
    st.header(f"📜 历史口袋 ({len(st.session_state.history)})")
    if st.button("🗑️ 清空所有历史", help="慎点！会清空所有记录"):
        st.session_state.history = []
        save_data() # 立即保存清空状态
        st.rerun()

    if st.session_state.history:
        for i, item in enumerate(reversed(st.session_state.history)):
            icon = "🎬" if item.get('type') == 'script' else "📋"
            with st.expander(f"{icon} {item['time']} - {item['title']}"):
                st.markdown(item['content'])
                st.download_button("📥 下载", item['content'], file_name=f"{item['title']}.md", key=f"dl_{i}")
    else:
        st.info("口袋还是空的，快去生成第一个脚本吧！")
    
    # 语料库管理 (带保存)
    st.markdown("---")
    with st.expander(f"📚 语料库 ({len(st.session_state.knowledge)})"):
        new_data = st.text_area("临时粘贴新文案", height=100)
        if st.button("➕ 存入大脑"):
            if new_data:
                st.session_state.knowledge.append(new_data)
                save_data() # 立即保存新语料
                st.success("已永久存入！")
                time.sleep(1)
                st.rerun()

# 主界面逻辑
if mode == "📋 选题策划模式":
    st.subheader("🧠 AI 内容总监已就位")
    st.info("💡 输入一个大主题，AI 帮你拆解成具体的拍摄方向。")
    
    c1, c2 = st.columns([2, 1])
    with c1:
        topic_input = st.text_input("策划主题", placeholder="例如：各省童年味觉阴影")
    with c2:
        goal_input = st.text_input("预期数据", placeholder="例如：点赞 20w+")
        
    if st.button("✨ 生成选题简报", type="primary", use_container_width=True):
        if not api_key: st.error("请填入 Key")
        elif not topic_input: st.warning("请输入策划主题")
        else:
            with st.spinner('正在召开选题大脑风暴会...'):
                client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
                res = generate_plan(client, topic_input, goal_input)
                
                # 存入历史并保存到硬盘
                st.session_state.history.append({
                    "type": "plan",
                    "time": datetime.now().strftime("%H:%M"),
                    "title": f"策划_{topic_input}",
                    "content": res
                })
                save_data() # <--- 关键动作：保存！
                
                st.success("策划案已生成并自动保存！")
                st.markdown(res)

elif mode == "🎬 爆款脚本模式":
    st.subheader("✍️ 编剧助理已就位")
    c1, c2 = st.columns([1, 1])
    with c1:
        hotspot_input = st.text_input("输入确定热点", placeholder="例如：浙江年糕噩梦")
    with c2:
        keyword_input = st.text_input("核心关键词", placeholder="例如：噎住、巨大化、南普吐槽")
        
    if st.button("✨ 生成分镜脚本", type="primary", use_container_width=True):
        if not api_key: st.error("请填入 Key")
        elif not hotspot_input: st.warning("请输入热点")
        else:
            with st.spinner('正在撰写分镜...'):
                client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
                res = generate_script(client, hotspot_input, keyword_input, creativity, st.session_state.knowledge)
                
                # 存入历史并保存到硬盘
                st.session_state.history.append({
                    "type": "script",
                    "time": datetime.now().strftime("%H:%M"),
                    "title": f"脚本_{hotspot_input}",
                    "content": res
                })
                save_data() # <--- 关键动作：保存！
                
                st.success("脚本已生成并自动保存！")
                st.markdown(res)