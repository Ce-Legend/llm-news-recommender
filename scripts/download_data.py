"""
数据下载和准备脚本

本脚本提供两种方式获取真实新闻数据：
1. 使用内置的丰富示例数据（推荐，无需下载）
2. 下载THUCNews数据集（需要手动下载）

运行方式：
    python scripts/download_data.py
"""

import os
import sys
import json
import random

# 添加项目根目录到路径
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src import config


def create_rich_sample_dataset(output_path: str, num_per_category: int = 50):
    """
    创建丰富的示例数据集（包含更多真实风格的新闻）
    
    Args:
        output_path: 输出文件路径
        num_per_category: 每个类别的新闻数量
    """
    print("📝 正在生成丰富的示例数据集...")
    
    # 每个类别的多样化新闻模板
    news_templates = {
        "科技": [
            {"title": "ChatGPT引爆人工智能新浪潮，全球科技巨头竞相布局", "content": "OpenAI推出的ChatGPT在全球范围内引发热议，微软、谷歌、百度等科技巨头纷纷加大AI投入。"},
            {"title": "国产大模型百花齐放，通义千问、文心一言表现亮眼", "content": "阿里巴巴的通义千问、百度的文心一言等国产大模型相继发布，在多项测试中表现优异。"},
            {"title": "5G商用三周年：改变生活的十大应用场景", "content": "5G网络商用以来，在远程医疗、智能制造、无人驾驶等领域展现出巨大潜力。"},
            {"title": "量子计算取得重大突破，中国科学家创造新纪录", "content": "中国科学技术大学研究团队在量子计算领域取得重要进展，实现了新的量子优越性。"},
            {"title": "苹果发布Vision Pro，开启空间计算新时代", "content": "苹果公司发布首款混合现实头显Vision Pro，被认为是继iPhone之后最重要的产品。"},
            {"title": "特斯拉FSD完全自动驾驶技术获重大升级", "content": "特斯拉最新版本的FSD实现了端到端神经网络控制，自动驾驶能力显著提升。"},
            {"title": "华为Mate60系列突破封锁，搭载自研芯片", "content": "华为新旗舰手机Mate60系列发布，搭载国产先进制程芯片，引发广泛关注。"},
            {"title": "OpenAI推出GPT-4 Turbo，性能大幅提升成本降低", "content": "OpenAI在开发者大会上发布GPT-4 Turbo，支持128K上下文，API价格大幅下降。"},
            {"title": "谷歌发布Gemini大模型，挑战GPT-4霸主地位", "content": "谷歌正式发布Gemini系列大模型，在多项基准测试中超越GPT-4。"},
            {"title": "机器人产业爆发，人形机器人成新风口", "content": "特斯拉Optimus、小米CyberOne等人形机器人相继亮相，产业投资热度高涨。"},
        ],
        "财经": [
            {"title": "A股三大指数集体收涨，成交额突破万亿", "content": "今日A股市场表现强势，沪指涨幅超过2%，两市成交额突破1.2万亿元。"},
            {"title": "美联储宣布加息25个基点，市场反应平稳", "content": "美联储如期加息，联邦基金利率升至5.25%-5.50%区间，符合市场预期。"},
            {"title": "人民币汇率企稳回升，外资持续流入A股", "content": "近期人民币对美元汇率止跌回升，北向资金连续多日净买入。"},
            {"title": "新能源板块大涨，宁德时代市值重回万亿", "content": "新能源汽车产业链全线走强，锂电池龙头宁德时代股价创近期新高。"},
            {"title": "黄金价格突破2000美元，避险情绪升温", "content": "受地缘政治影响，国际金价持续攀升，现货黄金突破2000美元关口。"},
            {"title": "银行股集体走强，四大行市值创历史新高", "content": "工农中建四大国有银行股价齐创新高，总市值合计超过5万亿元。"},
            {"title": "比特币突破4万美元，加密货币市场回暖", "content": "比特币价格持续上涨突破4万美元大关，带动加密货币市场整体走强。"},
            {"title": "中国经济数据超预期，GDP增速达5.2%", "content": "国家统计局公布数据显示，前三季度GDP同比增长5.2%，超出市场预期。"},
            {"title": "茅台股价再创新高，白酒板块持续火热", "content": "贵州茅台股价突破1800元，总市值超过2.2万亿元，带动白酒板块上涨。"},
            {"title": "券商板块异动拉升，市场情绪明显好转", "content": "多只券商股涨停，板块整体涨幅超过5%，反映市场信心正在恢复。"},
        ],
        "体育": [
            {"title": "世界杯：阿根廷夺冠，梅西圆梦大力神杯", "content": "卡塔尔世界杯决赛，阿根廷点球大战击败法国，梅西终于捧起大力神杯。"},
            {"title": "NBA：湖人逆转勇士，詹姆斯砍下40分", "content": "NBA常规赛焦点对决，湖人队第四节逆转勇士，勒布朗·詹姆斯拿下40分。"},
            {"title": "中超联赛：上海海港提前夺冠", "content": "中超联赛倒数第二轮，上海海港提前锁定本赛季冠军。"},
            {"title": "网球：郑钦文创造历史，闯入大满贯四强", "content": "中国网球选手郑钦文在澳网公开赛中表现出色，成功晋级女单四强。"},
            {"title": "国足世预赛首战告捷，武磊梅开二度", "content": "世界杯亚洲区预选赛，中国队2-0战胜对手，武磊贡献两粒进球。"},
            {"title": "CBA：广东队十连胜领跑积分榜", "content": "CBA常规赛广东队取得十连胜，以全胜战绩领跑积分榜。"},
            {"title": "奥运会：中国代表团金牌数创新高", "content": "巴黎奥运会中国代表团表现出色，金牌总数有望创造历史新高。"},
            {"title": "F1：汉密尔顿宣布转投法拉利", "content": "七届F1世界冠军刘易斯·汉密尔顿宣布下赛季将加盟法拉利车队。"},
            {"title": "乒乓球：国乒包揽世乒赛全部金牌", "content": "世界乒乓球锦标赛落幕，中国队包揽全部五项冠军。"},
            {"title": "马拉松：基普乔格再破世界纪录", "content": "肯尼亚选手基普乔格在柏林马拉松中再次打破世界纪录。"},
        ],
        "娱乐": [
            {"title": "《流浪地球2》票房突破40亿，国产科幻崛起", "content": "春节档电影《流浪地球2》持续热映，累计票房突破40亿元。"},
            {"title": "周杰伦演唱会一票难求，黄牛价炒至万元", "content": "周杰伦巡回演唱会门票开售即秒空，二手市场价格被炒至高位。"},
            {"title": "《繁花》收视率破2，胡歌表演获好评", "content": "电视剧《繁花》持续热播，收视率突破2%，胡歌的表演广受好评。"},
            {"title": "TFBOYS十周年演唱会创纪录", "content": "TFBOYS成立十周年演唱会在西安举办，线上线下观看人次破亿。"},
            {"title": "迪丽热巴新剧官宣，搭档实力派演员", "content": "迪丽热巴主演的新剧正式官宣，阵容强大引发期待。"},
            {"title": "《狂飙》成为年度爆款，张颂文走红", "content": "电视剧《狂飙》播出后引发追剧热潮，演员张颂文人气飙升。"},
            {"title": "Taylor Swift巡演创造吉尼斯世界纪录", "content": "Taylor Swift的Eras Tour成为史上最卖座的音乐巡演。"},
            {"title": "《封神》系列开启中国神话宇宙", "content": "电影《封神第一部》上映后口碑票房双收，续作备受期待。"},
            {"title": "易烊千玺获金鸡奖最佳新人", "content": "第35届金鸡奖颁奖典礼，易烊千玺凭借出色表演获得最佳新人奖。"},
            {"title": "春晚节目单公布，沈腾马丽再搭档", "content": "央视春晚节目单正式公布，沈腾马丽将再度合作带来小品。"},
        ],
        "教育": [
            {"title": "高考改革新政：多省宣布取消文理分科", "content": "教育部推进高考综合改革，多个省份宣布将取消传统文理分科模式。"},
            {"title": "考研报名人数首次下降，就业压力是主因", "content": "2024年考研报名人数出现下降，分析认为与就业市场变化有关。"},
            {"title": "ChatGPT进校园引争议，多地出台使用规范", "content": "人工智能工具在教育领域的应用引发讨论，部分学校制定使用指南。"},
            {"title": "双减政策落地两年，课外培训市场大变", "content": "双减政策实施以来，学科类培训机构大幅减少，素质教育受青睐。"},
            {"title": "清华北大公布招生计划，强基计划扩招", "content": "清华大学、北京大学公布本年度招生计划，强基计划招生人数增加。"},
            {"title": "教师资格证考试报名火爆，竞争加剧", "content": "教师资格证考试报名人数创新高，教师职业吸引力持续提升。"},
            {"title": "中小学心理健康教育受重视", "content": "教育部要求加强中小学生心理健康教育，配备专业心理教师。"},
            {"title": "职业教育改革深化，校企合作新模式", "content": "职业教育法修订后，产教融合、校企合作模式不断创新。"},
            {"title": "留学热度回升，出国读研人数增长", "content": "疫情后留学市场快速恢复，出国攻读硕士学位的人数明显增加。"},
            {"title": "在线教育平台转型，素质教育成新赛道", "content": "原学科培训机构纷纷转型，编程、美术、音乐等素质教育课程增长。"},
        ],
        "游戏": [
            {"title": "《原神》4.0版本上线，枫丹地区开放", "content": "米哈游《原神》4.0版本正式更新，水之国枫丹对外开放。"},
            {"title": "《王者荣耀》S33赛季开启，新英雄上线", "content": "王者荣耀新赛季开启，全新英雄和皮肤同步上线。"},
            {"title": "Steam秋季特卖开启，多款大作史低价", "content": "Steam平台秋季特卖活动开始，数千款游戏打折促销。"},
            {"title": "《艾尔登法环》DLC公布，玩家期待值爆表", "content": "FromSoftware公布《艾尔登法环》大型DLC预告，将于明年发售。"},
            {"title": "PS5国行销量突破100万台", "content": "索尼PlayStation 5国行版累计销量突破百万大关。"},
            {"title": "《黑神话：悟空》发布新预告，画面惊艳", "content": "国产3A游戏《黑神话：悟空》发布最新实机演示，视觉效果震撼。"},
            {"title": "电竞入亚运：中国队夺得首金", "content": "杭州亚运会电子竞技项目，中国队在英雄联盟项目中夺金。"},
            {"title": "任天堂Switch 2传闻不断，或明年发布", "content": "任天堂下一代主机Switch 2的消息持续流出，预计明年正式公布。"},
            {"title": "《绝地求生》推出新地图，重回巅峰热度", "content": "《绝地求生》全新地图上线，吸引大量玩家回归。"},
            {"title": "《崩坏：星穹铁道》获TGA最佳移动游戏", "content": "米哈游《崩坏：星穹铁道》在TGA颁奖典礼上获得最佳移动游戏奖。"},
        ],
        "房产": [
            {"title": "多地取消限购，一线城市政策松绑", "content": "广州、深圳等一线城市相继优化限购政策，释放购房需求。"},
            {"title": "房贷利率创新低，首套房最低3.8%", "content": "多家银行下调房贷利率，首套房贷款利率降至历史低位。"},
            {"title": "保交楼工作推进，多个项目复工", "content": "各地保交楼工作取得进展，一批停工项目陆续复工交付。"},
            {"title": "北京二手房成交量回暖，看房客增多", "content": "北京二手房市场出现回暖迹象，带看量和成交量均有所上升。"},
            {"title": "房企融资环境改善，多家企业发债成功", "content": "房地产融资政策持续优化，多家房企成功发行债券。"},
            {"title": "公积金贷款额度上调，支持刚需购房", "content": "多地上调住房公积金贷款最高额度，支持职工购买首套住房。"},
            {"title": "老旧小区改造提速，惠及千万居民", "content": "城镇老旧小区改造工程加速推进，改善居民居住环境。"},
            {"title": "长租公寓市场规范化，监管政策出台", "content": "住建部发布长租公寓管理规定，规范市场运营秩序。"},
            {"title": "房产税试点城市扩围讨论升温", "content": "房产税改革讨论持续，专家建议稳步扩大试点范围。"},
            {"title": "碧桂园债务重组方案公布", "content": "碧桂园公布境外债务重组方案，寻求与债权人达成协议。"},
        ],
        "时尚": [
            {"title": "巴黎时装周：中国设计师作品亮相", "content": "2024春夏巴黎时装周，多位中国设计师携作品登上国际舞台。"},
            {"title": "奢侈品牌涨价潮：LV、香奈儿齐提价", "content": "多个奢侈品牌宣布涨价，部分热门单品涨幅超过10%。"},
            {"title": "国潮品牌崛起，李宁安踏海外扩张", "content": "中国运动品牌加速国际化布局，在海外市场获得认可。"},
            {"title": "可持续时尚成趋势，环保材料受追捧", "content": "越来越多品牌推出环保系列，可持续时尚理念深入人心。"},
            {"title": "美妆市场回暖，国货品牌逆势增长", "content": "花西子、完美日记等国货美妆品牌表现亮眼，市场份额提升。"},
            {"title": "运动风穿搭持续流行，瑜伽裤成爆款", "content": "运动休闲风格持续受欢迎，瑜伽裤等单品销量大增。"},
            {"title": "男士护肤市场增长迅速，新品牌涌现", "content": "男性护肤意识提升，男士护肤品市场规模快速扩大。"},
            {"title": "二手奢侈品交易火爆，年轻人成主力", "content": "二手奢侈品电商平台交易活跃，Z世代消费者占比提升。"},
            {"title": "设计师联名款引抢购，限量发售秒空", "content": "知名设计师与快时尚品牌联名系列发售，线上线下均被抢购一空。"},
            {"title": "虚拟时尚兴起，数字服装进入市场", "content": "元宇宙热潮下，虚拟服装、数字时尚NFT成为新兴市场。"},
        ],
        "社会": [
            {"title": "全国人口数据公布，老龄化趋势加速", "content": "国家统计局公布人口数据，60岁以上人口占比持续上升。"},
            {"title": "新就业形态劳动者权益保障加强", "content": "外卖骑手、网约车司机等新就业形态劳动者权益保护政策出台。"},
            {"title": "反诈宣传深入社区，电信诈骗案件下降", "content": "全国反诈宣传活动持续开展，电信网络诈骗发案数明显下降。"},
            {"title": "垃圾分类全面推进，多地见成效", "content": "垃圾分类制度在更多城市落地，居民分类意识显著提升。"},
            {"title": "养老服务体系完善，社区养老受关注", "content": "各地加快养老服务设施建设，社区嵌入式养老模式推广。"},
            {"title": "医保改革持续深化，报销范围扩大", "content": "新版医保目录发布，更多创新药品纳入报销范围。"},
            {"title": "共享单车规范管理，乱停放问题改善", "content": "多地出台共享单车管理新规，城市骑行环境得到改善。"},
            {"title": "网络直播带货监管加强", "content": "市场监管部门加大直播带货监管力度，规范主播行为。"},
            {"title": "个人信息保护法实施，隐私安全受重视", "content": "个人信息保护法实施以来，APP过度收集信息问题明显改善。"},
            {"title": "志愿服务蔚然成风，注册志愿者超2亿", "content": "全国注册志愿者人数突破2亿，志愿服务精神深入人心。"},
        ],
        "时政": [
            {"title": "全国两会胜利闭幕，政府工作报告发布", "content": "十四届全国人大二次会议闭幕，通过政府工作报告等文件。"},
            {"title": "中央经济工作会议召开，明确明年重点", "content": "中央经济工作会议在北京召开，部署明年经济工作重点任务。"},
            {"title": "国家领导人出访东盟国家，深化合作", "content": "国家领导人对东南亚国家进行国事访问，签署多项合作协议。"},
            {"title": "乡村振兴战略深入实施，成效显著", "content": "乡村振兴战略全面推进，农村人居环境持续改善。"},
            {"title": "生态文明建设取得新进展", "content": "全国生态环境质量持续改善，蓝天保卫战成效明显。"},
            {"title": "高质量发展成为主旋律", "content": "各地贯彻新发展理念，推动经济高质量发展。"},
            {"title": "共建一带一路十周年成果丰硕", "content": "一带一路倡议提出十周年，合作成果惠及沿线国家。"},
            {"title": "数字中国建设加速推进", "content": "数字经济发展迅速，数字政府建设成效显著。"},
            {"title": "粤港澳大湾区建设迈上新台阶", "content": "大湾区融合发展深入推进，跨境基础设施互联互通。"},
            {"title": "自贸试验区扩围，改革红利释放", "content": "新一批自贸试验区获批设立，制度创新持续深化。"},
        ],
        "股票": [
            {"title": "北交所开市满两年，上市公司超200家", "content": "北京证券交易所运行满两年，上市公司数量稳步增加。"},
            {"title": "科创板注册制改革深化，IPO常态化", "content": "科创板注册制改革持续深化，服务科技创新能力提升。"},
            {"title": "半导体板块大涨，国产替代概念火热", "content": "半导体行业利好频出，国产芯片概念股集体上涨。"},
            {"title": "新能源汽车产业链全线走强", "content": "新能源汽车销量持续增长，带动产业链个股表现。"},
            {"title": "白酒股分化明显，龙头股创新高", "content": "白酒板块走势分化，头部企业股价表现强势。"},
            {"title": "光伏板块调整，机构称长期看好", "content": "光伏板块近期回调，分析师认为调整后仍具投资价值。"},
            {"title": "医药股迎来布局窗口期", "content": "医药板块估值处于历史低位，机构建议关注创新药。"},
            {"title": "人工智能概念股持续活跃", "content": "AI大模型热潮带动相关概念股持续上涨。"},
            {"title": "央企估值重塑，中字头股票走强", "content": "中国特色估值体系建设推进，央企国企股价表现活跃。"},
            {"title": "券商股异动，市场情绪回暖信号", "content": "券商板块集体上涨，被视为市场情绪改善的风向标。"},
        ],
    }
    
    all_news = []
    news_id = 1
    
    for category, templates in news_templates.items():
        for i in range(num_per_category):
            # 从模板中选择
            template = templates[i % len(templates)].copy()
            
            # 添加一些变化
            if i >= len(templates):
                suffix = f"（第{i // len(templates) + 1}期）"
                template['title'] = template['title'].replace("，", suffix + "，", 1) if "，" in template['title'] else template['title'] + suffix
            
            template['category'] = category
            template['full_text'] = f"{template['title']} {template['content']}"
            template['id'] = news_id
            news_id += 1
            
            all_news.append(template)
    
    # 打乱顺序
    random.shuffle(all_news)
    
    # 保存
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(all_news, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 丰富示例数据集已创建: {output_path}")
    print(f"📊 共 {len(all_news)} 条新闻，覆盖 {len(news_templates)} 个类别")
    
    # 统计各类别数量
    category_counts = {}
    for news in all_news:
        cat = news['category']
        category_counts[cat] = category_counts.get(cat, 0) + 1
    
    print("\n📈 各类别数量：")
    for cat, count in sorted(category_counts.items()):
        print(f"   {cat}: {count} 条")


def prepare_thucnews_data():
    """
    准备THUCNews数据集（需要手动下载）
    
    下载地址：
    1. 清华云盘: https://cloud.tsinghua.edu.cn/d/d9e07d4d62f244c4a9fe/
    2. 或其他镜像源
    
    下载后将数据放入 data/raw/THUCNews/ 目录
    """
    print("""
╔══════════════════════════════════════════════════════════════╗
║              THUCNews 数据集使用说明                          ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  1. 下载数据集：                                              ║
║     - 清华云盘（推荐）                                        ║
║     - 或搜索 "THUCNews 数据集下载"                            ║
║                                                              ║
║  2. 解压后的目录结构：                                        ║
║     data/raw/THUCNews/                                       ║
║     ├── 财经/                                                ║
║     │   ├── 0.txt                                           ║
║     │   ├── 1.txt                                           ║
║     │   └── ...                                             ║
║     ├── 体育/                                                ║
║     ├── 科技/                                                ║
║     └── ...                                                  ║
║                                                              ║
║  3. 运行数据处理：                                            ║
║     python scripts/download_data.py --use-thucnews          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    thucnews_path = os.path.join(config.RAW_DATA_DIR, "THUCNews")
    if os.path.exists(thucnews_path):
        print("✅ 检测到 THUCNews 数据集目录")
        
        # 使用数据处理器加载
        from src.data_processor import NewsDataProcessor
        
        processor = NewsDataProcessor()
        news_data = processor.load_thucnews_data(thucnews_path, max_samples_per_category=100)
        
        if news_data:
            output_path = os.path.join(config.PROCESSED_DATA_DIR, "news_data.json")
            processor.prepare_dataset(output_path)
            print(f"\n✅ 数据处理完成！")
            print(f"📁 数据保存至: {output_path}")
        else:
            print("❌ 未能加载数据，请检查目录结构")
    else:
        print(f"❌ 未找到数据集目录: {thucnews_path}")
        print("请按照上述说明下载并放置数据集")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="新闻数据准备脚本")
    parser.add_argument("--use-thucnews", action="store_true", help="使用THUCNews数据集")
    parser.add_argument("--samples", type=int, default=50, help="每个类别的样本数量")
    
    args = parser.parse_args()
    
    if args.use_thucnews:
        prepare_thucnews_data()
    else:
        output_path = os.path.join(config.PROCESSED_DATA_DIR, "news_data.json")
        create_rich_sample_dataset(output_path, num_per_category=args.samples)
        
        print("\n" + "="*60)
        print("📌 下一步：重新启动应用以加载新数据")
        print("   python app.py")
        print("="*60)
        
        # 删除旧的向量文件，强制重新生成
        embeddings_path = os.path.join(config.EMBEDDINGS_DIR, "news_embeddings.npy")
        if os.path.exists(embeddings_path):
            os.remove(embeddings_path)
            print("\n🗑️ 已删除旧向量文件，下次启动时将重新生成")


if __name__ == "__main__":
    main()

