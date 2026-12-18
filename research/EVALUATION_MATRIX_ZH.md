# 图像幽默 Caption 文献评估对比

检索截至：2026-12-18

图像到幽默 caption：漫画、照片、梗图、大喜利；GIF 单列。系统性检索工作清单，不宣称全球穷尽。extracted=已核实评估段；partial=已确认相关但细节未完成提取；adjacent=相关任务，不能作为生成主榜。

此表记录协议，不转录不具可比性的历史分数。extracted只表示已找到评估证据，不表示每个实现细节均已复现。

## Culture-Aware Humorous Captioning: Multimodal Humor Generation across Cultural Contexts

2026 · arXiv 2604.18091 v1 · extracted

[原始来源](https://arxiv.org/html/2604.18091v1) · 定位：§7 evaluation；§7.5 judge validation

| 项目 | 记录 |
|---|---|
| 数据 | CLoT源图像；Western/Eastern；benchmark1000图 |
| 评估 | 六维：image relevance、contextual fit、semantic richness、reasonableness、humor、creativity，10分制 |
| 评审者 | 多模态LLM judge；400 pair validation分明显/细微质量差；GPT-5.1、Gemini-3-Flash-Preview、Sonnet4.5 |
| 统计 | 按文化场景分列；judge相对偏好一致性验证 |
| 可比性限制 | judge验证是pairwise，不意味着绝对分数已校准；同一judge提供训练reward存在自偏好风险。 |

## On the Wings of Imagination: Conflicting Script-based Multi-role Framework for Humor Caption Generation (HOMER)

2026 · ICLR 2026 / arXiv v1 · extracted

[原始来源](https://arxiv.org/html/2602.06423v1) · 定位：§3.1–3.2, §3.5, Appendix B.3/B.8/B.13

| 项目 | 记录 |
|---|---|
| 数据 | Humor in AI；Electronic Sheep；扩展 meme |
| 评估 | 5 candidates、5 trials；Pass@1/3/5；GPT-5 判断是否胜过 human reference；人评1–5；Distinct-N、NLI diversity |
| 评审者 | GPT-5 为主，GPT-4.1 补充；人工相关性门控：不相关记1 |
| 统计 | 文中 Wilcoxon signed-rank、Pearson agreement |
| 可比性限制 | 正文20位评审/5600评分；B.8又出现2800及12位评审，存在内文冲突。人类参考组的逐候选抽样应核对代码。此项目固定reference属于显式适配，不声称逐项复现。 |

## HUMORCHAIN: Theory-Guided Multi-Stage Reasoning for Interpretable Multimodal Humor Generation

2026 · CVPR 2026 · extracted

[原始来源](https://openaccess.thecvf.com/content/CVPR2026/papers/Zhang_HUMORCHAIN_Theory-Guided_Multi-Stage_Reasoning_for_Interpretable_Multimodal_Humor_Generation_CVPR_2026_paper.pdf) · 定位：§4.1, §5.1–5.2, Tables 3–5；Supplement Appendix H

| 项目 | 记录 |
|---|---|
| 数据 | Meme-Image-No-Text、Oogiri-GO、OxfordTVG-HIC |
| 评估 | 人工pairwise win rate；Arena Elo/Bradley–Terry；单caption幽默二分类；Distinct1/2、BERT/CLIP、EA/GM |
| 评审者 | 人工比较和单句评价；另有训练的humor discriminator |
| 统计 | pairwise显著性与全局相对排名 |
| 可比性限制 | 不同对比组数量不同；Elo/BT依赖比较图。判别器是系统组件，不能同时作为独立最终裁判。 |

## Hybrid humor: Investigating AI's potential in cartoon caption writing

2026 · AI Magazine 47(2) · extracted

[原始来源](https://onlinelibrary.wiley.com/doi/full/10.1002/aaai.70064) · 定位：evaluation pipeline / survey user study

| 项目 | 记录 |
|---|---|
| 数据 | IEEE Computer cartoons；去掉最终speech balloon文字 |
| 评估 | GPT4o候选对原caption的survey比较；幽默与上下文契合 |
| 评审者 | 人类survey |
| 统计 | 按cartoon统计比较决策 |
| 可比性限制 | 图像含上下文和叙事约束，与NYCC单图无文字条件不同。 |

## SemEval-2026 Task 1: MWAHAHA, Models Write Automatic Humor And Humans Annotate

2026 · SemEval 2026 · extracted

[原始来源](https://aclanthology.org/2026.semeval-1.454/) · 定位：Subtask B；§6 Evaluation

| 项目 | 记录 |
|---|---|
| 数据 | B1 GIF-caption；B2 GIF+text completion；文本A单列 |
| 评估 | Chatbot-Arena式pairwise human preference；Elo rankings和CI |
| 评审者 | 人类偏好 |
| 统计 | Elo-based rankings；注意CI重叠 |
| 可比性限制 | GIF是动态输入，不能和静态图像共同平均；37队系统不是37个独立benchmark。 |

## Warai Transformer: Transformer を用いた画像に対する大喜利生成AI

2026 · Journal of Signal Processing 30(5),173 · extracted

[原始来源](https://www.jstage.jst.go.jp/article/jsp/30/5/30_173/_article/-char/en) · 定位：§5.4.2, Fig.7, Table7；PDF p.187–188

| 项目 | 记录 |
|---|---|
| 数据 | 日语大喜利image-caption pairs |
| 评估 | 盲化随机顺序：面白い/やや面白い/やや面白くない/面白くない四级；另报告训练loss与定性例子 |
| 评审者 | 16人，634评分；7种生成来源 |
| 统计 | chi-square和Cramér V；作者指出重复参与和ordinal尺度的限制 |
| 可比性限制 | 同一参与者可多次回答，原文指出独立性限制；loss不是幽默端点。 |

## BOTTLEHUMOR: Self-Informed Humor Explanation using the Information Bottleneck Principle

2025 · Findings of ACL 2025 · adjacent

[原始来源](https://aclanthology.org/2025.findings-acl.1163/) · 定位：humor explanation task

| 项目 | 记录 |
|---|---|
| 数据 | multimodal humor explanation |
| 评估 | explanation质量；不是caption幽默生成分数 |
| 评审者 | 见原文explanation evaluation |
| 统计 | 不纳入caption主比较 |
| 可比性限制 | 可用于latent机制解释诊断，但不能替代最终caption人评。 |

## AI Humor Generation: Cognitive, Social and Creative Skills for Effective Humor

2025 · arXiv 2502.07981 · extracted

[原始来源](https://arxiv.org/html/2502.07981v1) · 定位：§4 Humor Rating Study；§5 generalization

| 项目 | 记录 |
|---|---|
| 数据 | Instagram图像与top5评论；Flickr/美术馆各30图补充 |
| 评估 | 每图15 captions：人类5、GPT4o 5、HumorSkills 5；1–5 funniness |
| 评审者 | 目标Gen-Z Instagram humor受众；盲化且随机顺序；主研究32人 |
| 统计 | 混合效应回归，考虑rater/image |
| 可比性限制 | 受众特定，不等价NYCC幽默。图像和受众的随机效应不能被多个caption当独立样本取代。 |

## Innovative Thinking, Infinite Humor: Humor Research of Large Language Models through Structured Thought Leaps

2025 · ICLR 2025 · adjacent

[原始来源](https://proceedings.iclr.cc/paper_files/paper/2025/file/6794f555524c9069e26970a408d353cc-Paper-Conference.pdf) · 定位：Appendix A.6 user study

| 项目 | 记录 |
|---|---|
| 数据 | Ruozhiba等对话幽默；200验证问题user study |
| 评估 | humor judgment和人工creative response preference |
| 评审者 | 人类；原任务对话 |
| 统计 | 任务分列 |
| 可比性限制 | HOMER适配LoL做图像caption，与原论文的对话评价不是同一协议。 |

## Probing the Limits of Stylistic Alignment in Vision-Language Models

2025 · arXiv 2509.25568 v1 · extracted

[原始来源](https://arxiv.org/html/2509.25568v1) · 定位：§2–3, Appendix A.1

| 项目 | 记录 |
|---|---|
| 数据 | New Yorker；Flickr humor/romantic；Qwen2.5-VL-3B |
| 评估 | WR-LogP：目标stylized reference的长度归一log概率是否超过factual reference；Style-Acc：生成caption的style分类 |
| 评审者 | 模型自身条件似然；独立训练的binary classifier |
| 统计 | 随preference data预算的曲线；部分实验重复采样seed |
| 可比性限制 | WR-LogP不是人类或LLM judge生成偏好胜率，不可和pairwise win rate混用。 |

## UnMA-CapSumT: Unified and Multi-Head Attention-driven Caption Summarization Transformer

2025 · JVCIR / arXiv 2412.11836 (2024预印本) · partial

[原始来源](https://arxiv.org/abs/2412.11836) · 定位：Results and Discussions待全文提取

| 项目 | 记录 |
|---|---|
| 数据 | Flickr8K、公开FlickrStyle10K子集 |
| 评估 | caption/summarization指标；精确metric实现待核对 |
| 评审者 | 待核对 |
| 统计 | 待核对 |
| 可比性限制 | 融合factual/romantic/humorous摘要任务，不等价单句幽默主任务。 |

## Let's Think Outside the Box: Exploring Leap-of-Thought in Large Language Models with Creative Humor Generation

2024 · CVPR 2024 · extracted

[原始来源](https://arxiv.org/abs/2312.02439) · 定位：§5；Appendix C/E

| 项目 | 记录 |
|---|---|
| 数据 | Oogiri-GO；I2T/T2T/IT2T；英语、中文、日语 |
| 评估 | 3T1 selection accuracy、rank NDCG；创造生成例子/补充评价 |
| 评审者 | 标准化选择与排名任务；人类构建数据 |
| 统计 | 按任务/语言报告 |
| 可比性限制 | 选择已有答案和生成新caption不等价；I2T结果应单列。CLoT原始训练方法与HOMER中适配版本需区分。 |

## Control With Style: Style Embedding-Based Variational Autoencoder for Controlled Stylized Caption Generation Framework

2024 · IEEE TCDS 16(6) · partial

[原始来源](https://doi.org/10.1109/TCDS.2024.3405573) · 定位：作者官方publication list确认；全文评估待获取

| 项目 | 记录 |
|---|---|
| 数据 | stylized image captioning含humorous |
| 评估 | 精确指标、量表待原文提取 |
| 评审者 | 待原文 |
| 统计 | 待原文 |
| 可比性限制 | 无全文证据不填写具体数值。 |

## Humor in AI: Massive Scale Crowd-Sourced Preferences and Benchmarks for Cartoon Captioning

2024 · NeurIPS Datasets and Benchmarks 2024 · extracted

[原始来源](https://arxiv.org/html/2406.10522v1) · 定位：§4.1–4.2, Table 2–3, Appendix B/C

| 项目 | 记录 |
|---|---|
| 数据 | NYCC；91 held-out cartoons用于生成比较；200 contests用于judge验证 |
| 评估 | Group Overall、Group Best Pick；每组10 captions；参考Top10、200–209、1000–1009、median |
| 评审者 | Overall：GPT-4-Turbo + Hessel文字描述；Best Pick：GPT-4o-vision + 原图；5-shot提示 |
| 统计 | 报告win rate及误差；人类crowd和expert校验 |
| 可比性限制 | 组整体与组内最佳是不同端点。更换judge、5-shot、描述或参考组都需要重跑所有方法。 |

## Content-Specific Humorous Image Captioning Using Incongruity Resolution Chain-of-Thought

2024 · Findings of NAACL 2024 · extracted

[原始来源](https://aclanthology.org/2024.findings-naacl.152/) · 定位：§3, §6, Appendix F；PDF pp.2350,2353–2354,2362

| 项目 | 记录 |
|---|---|
| 数据 | ImgFlip/Bokete/NYCC各131，共393；部分指标仅250共同成功格式样本 |
| 评估 | Self-CIDEr、mBLEU、Div-1；人工6选1及与human两两比较 |
| 评审者 | 美国AMT workers；每个任务10名worker；提供选择理由 |
| 统计 | 人评投票及误差；内容特异性指标 |
| 可比性限制 | 内容特异性不等于幽默。共同格式成功子集会排除失败，最终比较需同时报告全样本有效率。 |

## Appropriate Incongruity Driven Human-AI Collaborative Tool to Assist Novices in Humorous Content Generation

2024 · IUI 2024 · extracted

[原始来源](https://doi.org/10.1145/3640543.3645161) · 定位：two-part user study

| 项目 | 记录 |
|---|---|
| 数据 | cartoon-caption co-writing |
| 评估 | 工具辅助与无辅助caption幽默偏好；过程用户体验 |
| 评审者 | 20名创作者；66名caption评审 |
| 统计 | 两阶段用户研究 |
| 可比性限制 | human+AI协作与纯模型生成分榜。 |

## Text Location-Aware Framework for Chinese Meme Generation

2024 · IEEE Access；DOI2024，机构索引2025存在差异 · partial

[原始来源](https://doi.org/10.1109/ACCESS.2024.3401174) · 定位：Experiments；机构原始题录

| 项目 | 记录 |
|---|---|
| 数据 | 中文meme含text位置标注 |
| 评估 | caption质量与text位置预测；完整humor user-study量表待核对 |
| 评审者 | 待全文确认 |
| 统计 | 空间位置与幽默质量分开 |
| 可比性限制 | 年份元数据冲突保留；布局任务结果不能当caption幽默分数。 |

## MemeCraft: Contextual and Stance-Driven Multimodal Meme Generation

2024 · The Web Conference 2024 · extracted

[原始来源](https://arxiv.org/abs/2403.14652) · 定位：Human Evaluation；官方repo Social-AI-Studio/MemeCraft

| 项目 | 记录 |
|---|---|
| 数据 | stance/social-movement-driven meme generation |
| 评估 | authenticity、hilarity、message conveyance、persuasiveness、hatefulness人工五方面 |
| 评审者 | 人类；官方实现列出五项准则 |
| 统计 | 主文与官方实现；具体样本分配需依原文 |
| 可比性限制 | 输入是立场/文本并检索模板，不能与给定固定图像caption直接合并。 |

## ConZIC: Controllable Zero-Shot Image Captioning by Sampling-Based Polishing

2023 · CVPR 2023 · extracted

[原始来源](https://openaccess.thecvf.com/content/CVPR2023/supplemental/Zeng_ConZIC_Controllable_Zero-Shot_CVPR_2023_supplemental.pdf) · 定位：Supplement Table 5

| 项目 | 记录 |
|---|---|
| 数据 | FlickrStyle humorous/romantic；原文supp称Flickrstyle8k |
| 评估 | BLEU3、METEOR、CLIP-S、TextCNN style accuracy |
| 评审者 | automatic reference、image-text相似度、style分类器 |
| 统计 | 按style报告 |
| 可比性限制 | 正文/补充数据名称需核对实际split；不能因都叫FlickrStyle就认为可直接比。 |

## Visual Captioning at Will: Describing Images and Videos Guided by a Few Stylized Sentences

2023 · ACM Multimedia 2023 · adjacent

[原始来源](https://arxiv.org/abs/2307.16399) · 定位：§4.4, §5.2

| 项目 | 记录 |
|---|---|
| 数据 | few-shot stylized image/video captioning |
| 评估 | BLEU/METEOR/CIDEr、CLIPScore、style accuracy；human relevance/style各0–3 |
| 评审者 | 13名英语流利志愿者；30图×6style×3models |
| 统计 | 六style人评和自动指标 |
| 可比性限制 | 原文这6个人评style未包括humorous，应移出直接幽默生成主比较。 |

## Generative Model of Suitable Meme Sentences for Images Using AutoEncoder

2023 · PRICAI 2023 · partial

[原始来源](https://www.pricai.org/2023/images/docs/PRICAI-2023-Technical-Program-v3.pdf) · 定位：原会议program确认；Warai §2.2是二手评估描述

| 项目 | 记录 |
|---|---|
| 数据 | Bokete images；日语大喜利 |
| 评估 | training loss及人工面白さ问卷，原评估量表尚待原文核实 |
| 评审者 | 人工；精确人数待原文 |
| 统计 | 待原文 |
| 可比性限制 | 只确认题录与相关性；不能把Warai介绍当成已完整阅读原方法。 |

## Do Androids Laugh at Electric Sheep? Humor Understanding Benchmarks from The New Yorker Caption Contest

2023 · ACL 2023 · adjacent

[原始来源](https://arxiv.org/abs/2209.06293) · 定位：matching、quality ranking、explanation generation

| 项目 | 记录 |
|---|---|
| 数据 | NYCC；pixels或human descriptions |
| 评估 | matching accuracy、finalist/nonfinalist ranking、explanation evaluation |
| 评审者 | human-established ranking和explanation评审 |
| 统计 | task-specific |
| 可比性限制 | 主要是理解/解释，不是新caption生成排行榜。 |

## OxfordTVG-HIC: Can Machine Make Humorous Captions from Images?

2023 · ICCV 2023 · extracted

[原始来源](https://openaccess.thecvf.com/content/ICCV2023/papers/Li_OxfordTVG-HIC_Can_Machine_Make_Humorous_Captions_from_Images_ICCV_2023_paper.pdf) · 定位：§5–6, Table 4–6

| 项目 | 记录 |
|---|---|
| 数据 | OxfordTVG-HIC，约2.9M image-caption pairs；Bokete/ImgFlip |
| 评估 | learned Humour Score、Benign Score、Parrot fluency、CLIP文本嵌入diversity |
| 评审者 | humor classifier：ResNet50+GPT2；benign：Vilio/Hateful Memes模型 |
| 统计 | 自动指标；humor分类器另测seen/unseen images |
| 可比性限制 | 不是BLEU主评价；训练分布相关的proxy不能替代跨域人评，需原checkpoint和split才可比较数值。 |

## Text-Only Training for Image Captioning using Noise-Injected CLIP (CapDec)

2022 · Findings of EMNLP 2022 · extracted

[原始来源](https://aclanthology.org/2022.findings-emnlp.299/) · 定位：Table 2: Style-Guided Captioning

| 项目 | 记录 |
|---|---|
| 数据 | FlickrStyle10K humorous/romantic |
| 评估 | BLEU1、BLEU3、METEOR、CIDEr |
| 评审者 | reference captions |
| 统计 | 分style报告 |
| 可比性限制 | 属于风格迁移指标，不能作为NYCC幽默主榜。 |

## Automatic Chinese Meme Generation Using Deep Neural Networks

2021 · IEEE Access 9 · partial

[原始来源](https://doi.org/10.1109/ACCESS.2021.3127324) · 定位：作者单位官方题录/abstract；full user study细节待提取

| 项目 | 记录 |
|---|---|
| 数据 | 3000images/30000中文meme texts |
| 评估 | 多个人类user studies；人机区分与质量/相关性；量表待全文核实 |
| 评审者 | 人类 |
| 统计 | 待原文 |
| 可比性限制 | 中文meme风格与英文NYCC不同；原文indistinguishability不是统计等效证明。 |

## Similar Scenes arouse Similar Emotions: Parallel Data Augmentation for Stylized Image Captioning

2021 · ACM Multimedia 2021 · extracted

[原始来源](https://arxiv.org/abs/2108.11912) · 定位：§4.4, Table 2

| 项目 | 记录 |
|---|---|
| 数据 | stylized caption datasets |
| 评估 | BLEU1/3、METEOR、CIDEr、BERT style accuracy、SRILM trigram perplexity |
| 评审者 | reference captions；四style分别训练BERT classifier |
| 统计 | 按模型/四style分列；augmentation差值 |
| 可比性限制 | style classifier与训练数据过滤条件重叠；PPL不完全对应stylishness，原文也指出。 |

## DeepHumor: Image-Based Meme Generation Using Deep Learning

2020 · 作者课程项目报告，非已确认同行评审论文 · partial

[原始来源](https://github.com/ilya16/deephumor) · 定位：作者repo及项目报告§5；出版状态非正式

| 项目 | 记录 |
|---|---|
| 数据 | 900k captions/300templates；seen/unseen images |
| 评估 | token perplexity；survey quality/humor/coherence；real-generated判断 |
| 评审者 | 作者报告人类survey；正式paper全文定位待归档 |
| 统计 | 应按seen/unseen、tokenization分开 |
| 可比性限制 | 课程项目报告与正式论文分别标记；不能从低PPL推导更幽默。 |

## MemCap: Memorizing Style Knowledge for Image Captioning

2020 · AAAI 2020 · extracted

[原始来源](https://cdn.aaai.org/ojs/6998/6998-13-10227-1-10-20200525.pdf) · 定位：Evaluation Metrics；Tables 1–2；PDF pp.12989–12990

| 项目 | 记录 |
|---|---|
| 数据 | FlickrStyle10K/SentiCap |
| 评估 | BLEU1/3、METEOR、CIDEr；logistic-regression style classification accuracy；SRILM trigram perplexity |
| 评审者 | reference captions、训练的style classifier；此处不据二手材料补造human评价 |
| 统计 | 单style和多style分别报告；classifier验证accuracy |
| 可比性限制 | style classifier不等于观众funniness；训练reward含CIDEr/style/PPL。 |

## Memeify: A Large-Scale Meme Generation System

2020 · CoDS COMAD 2020 / arXiv 1910.12279 v2 · extracted

[原始来源](https://arxiv.org/html/1910.12279v2) · 定位：§4.1–4.3

| 项目 | 记录 |
|---|---|
| 数据 | 1.1M captions/128classes；themes和customimage |
| 评估 | user satisfaction；real-vs-generated discrimination；theme recovery |
| 评审者 | 人工用户研究 |
| 统计 | 主题准确率；precision/recall/F1用于discrimination |
| 可比性限制 | 主题可恢复、人机难分不直接意味着更好笑；自定义图和已见模板应分开。 |

## Better Understanding: Stylized Image Captioning with Style Attention and Adversarial Training

2020 · Symmetry 12(12),1978 · extracted

[原始来源](https://www.mdpi.com/2073-8994/12/12/1978) · 定位：Evaluation / Experiments

| 项目 | 记录 |
|---|---|
| 数据 | FlickrStyle10K和style datasets |
| 评估 | caption relevance与language style；reference指标和style classifier |
| 评审者 | 自动与人工relevance/style |
| 统计 | 按style对照 |
| 可比性限制 | classifier style分数不等同观众funniness。 |

## MSCap: Multi-Style Image Captioning With Unpaired Stylized Text

2019 · CVPR 2019 · extracted

[原始来源](https://openaccess.thecvf.com/content_CVPR_2019/papers/Guo_MSCap_Multi-Style_Image_Captioning_With_Unpaired_Stylized_Text_CVPR_2019_paper.pdf) · 定位：Experiments；Roman/Humor table、human evaluation

| 项目 | 记录 |
|---|---|
| 数据 | FlickrStyle10K/SentiCap组合四style |
| 评估 | BLEU、METEOR、CIDEr、perplexity、TextCNN style accuracy；human relevance/style |
| 评审者 | TextCNN style judger；随机50图×4style人评 |
| 统计 | 按style分列 |
| 可比性限制 | style分类高分不证明幽默质量；caption reference与style judge都应固定。 |

## Neural Joking Machine: A Basic Study on Funny Caption Generation and Evaluation

2019 · Journal of JSPE 85(12) · partial

[原始来源](https://doi.org/10.2493/jjspe.85.1151) · 定位：期刊扩展版；需独立核对全文评估段

| 项目 | 记录 |
|---|---|
| 数据 | BoketeDB扩展 |
| 评估 | 人工评价和平台反馈；具体量表待全文提取 |
| 评审者 | 待核对 |
| 统计 | 待核对 |
| 可比性限制 | 与2018版属于同一研究系列，不能重复计成独立benchmark。 |

## Dank Learning: Generating Memes Using Deep Neural Networks

2018 · arXiv 1806.04510 v1 · extracted

[原始来源](https://arxiv.org/html/1806.04510v1) · 定位：§4.2 Results and Evaluation

| 项目 | 记录 |
|---|---|
| 数据 | memegenerator.net；image和可选template label |
| 评估 | perplexity；human区分real/generated；幽默0–10分 |
| 评审者 | 小规模人类测试；最终20memes/5people |
| 统计 | 均值/人机区分表现 |
| 可比性限制 | 非常小的人评不能证明人机等效；PPL不能跨tokenizer比较幽默。 |

## Neural Joking Machine: Humorous image captioning

2018 · CVPR Workshops / arXiv 1805.11850 · extracted

[原始来源](https://arxiv.org/html/1805.11850) · 定位：§5.1–5.3

| 项目 | 记录 |
|---|---|
| 数据 | BoketeDB；30 themes |
| 评估 | 三来源caption幽默排序；Bokete真实发帖stars |
| 评审者 | 16份独立问卷；不透露来源 |
| 统计 | 各名次比例；网站平均stars |
| 可比性限制 | 网站stars受曝光量影响，不能与新系统离线win rate直接对照。 |

## Punny Captions: Witty Wordplay in Image Descriptions

2018 · NAACL-HLT 2018 · extracted

[原始来源](https://aclanthology.org/N18-2121/) · 定位：§4 human evaluation

| 项目 | 记录 |
|---|---|
| 数据 | 图像条件puns；受词汇约束的human comparison |
| 评估 | 人工wittiness偏好；Turing-test式人机比较 |
| 评审者 | crowd majority，9 workers用于成对判断 |
| 统计 | 偏好比例 |
| 可比性限制 | 受词汇/style约束的human比较不代表开放式caption超越人类。 |

## Factual or Emotional: Stylized Image Captioning with Adaptive Learning and Attention

2018 · ECCV 2018 · partial

[原始来源](https://arxiv.org/abs/1807.03871) · 定位：Experiments；评估段待逐项完整提取

| 项目 | 记录 |
|---|---|
| 数据 | FlickrStyle10K、SentiCap |
| 评估 | reference caption指标和style评价；精确实现待核对 |
| 评审者 | 自动+人工细节待核对 |
| 统计 | 待核对 |
| 可比性限制 | positive/negative结果不能当humorous结果。 |

## StyleNet: Generating Attractive Visual Captions with Styles

2017 · CVPR 2017 · extracted

[原始来源](https://openaccess.thecvf.com/content_cvpr_2017/papers/Gan_StyleNet_Generating_Attractive_CVPR_2017_paper.pdf) · 定位：Experiments / FlickrStyle10K

| 项目 | 记录 |
|---|---|
| 数据 | FlickrStyle10K；humorous/romantic |
| 评估 | BLEU、METEOR等reference指标；human attractiveness评价 |
| 评审者 | reference-based automatic + human |
| 统计 | 自动分数和人类选择比例 |
| 可比性限制 | 幽默风格与真正逗笑有差别；公开数据子集划分必须一致。 |

## Inside Jokes: Identifying Humorous Cartoon Captions

2015 · KDD 2015 · adjacent

[原始来源](https://hyadatalab.com/papers/pHumor.pdf) · 定位：§2 caption phrasing / pairwise task

| 项目 | 记录 |
|---|---|
| 数据 | 16 NYCC cartoons；同图大量human captions |
| 评估 | 更好笑caption的pairwise identification |
| 评审者 | 人类偏好标签 |
| 统计 | pairwise预测 |
| 可比性限制 | 识别/排序不是caption生成。 |
