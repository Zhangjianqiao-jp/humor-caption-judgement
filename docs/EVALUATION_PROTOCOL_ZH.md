# 最终结果评估方案

本项目推荐一个统一比较协议，并保留两个论文风格适配协议。它们回答不同问题，分别报告。实现是本项目的设计选择；不能把所有规则归因于某一篇论文。

## 研究问题与比较对象

主问题：相同图像、相同基础模型、相同生成预算下，latent接口能否提升观众感受到的幽默？

至少比较直接生成/no-memory、HOMER文本计划、原词嵌入、真实hidden对齐、随机hidden对齐、打乱hidden对齐。最终质量主比较预注册为latent vs HOMER文本；其余机制对照是次要端点。计划恢复率、格式成功率、幽默质量分别统计。随机对齐若同样成功，说明参照拟合可能解释结果，不能归功于hidden语义。

另设能力上限轨道：各方法使用作者推荐模型与完整pipeline。但这不能与同骨干消融混合归因。公开API模型必须记录具体ID、日期、prompt hash、采样配置、总调用和成本；文字描述输入与原图输入分开。

## 数据与泄漏控制

按完整漫画/图像ID切分train/dev/test，不按caption随机切分。图像重复或近重复需离线审计；脚本会拒绝同字节多ID，并可用 `--forbidden-images` 拒绝训练/开发ID。预训练污染不能仅靠此项排除，应补充时间后移的新漫画测试，记录来源和发布日。

每个run只有一个dataset/split/language/culture。NYCC、照片、Bokete/ImgFlip、GIF分别报告。不同人类参考rank组也分别运行。生成说明、latent计划、方法名称不向评审提供；只展示原图与最终caption。需要描述输入的历史协议另做轨道，目前自动runner只实现原图轨道。

准备阶段固定所有image × system × trial × seed单元。caption生成失败也保留，`valid=false`；不得只挑所有方法恰好成功的共同子集。评审程序不会重新挑选最佳输出。

## 轨道A：统一人工主评价

每图每系统预先产生相同n条caption，seed配对仅用于控制采样配置，不意味着文本内容一致。主比较每个候选pair独立判断胜/平/负，评审不少于3名，语言与受众背景匹配。

每项含A/B交换的两个view，公开包中不包含view配对或方法映射。顺序随机；评审必须独立完成。正式研究应把两个view安排到有间隔的不同session，避免记忆影响。当前工作台随机任务顺序，但不自动强制跨session间隔或验证真实身份；评审组织者负责。

同一rater的两view必须一致且非unjudgeable才折叠为一个判断；不足 `min_raters` 时该单元未决。已完成判断给左侧方法胜1、平0.5、负0，先在候选/评审内平均，再在图片间平均。镜像和seed不是独立图片。

单caption比较预声明：一方格式无效则输；双方无效则平；完全相同有效caption则平。这些单元可自动处理，不借助judge。组比较的部分失败保留在原组，按整组/最佳的既定规则评判；不删条补生成。

附加1–5分（humor/grounding/originality/fluency）可用于描述，需分别说明标注覆盖率。当前脚本输出图片均值和评分数量，不声称这些可选分数已经完成混合效应推断。若要匹配HOMER人工评分，必须新增独立的绝对评分研究：无关caption记1，相关caption再评1–5，不把此页可选评分冒充同协议。

## 轨道B：HOMER风格适配

每图n=5、5个trial，报告k=1/3/5。对每条生成caption做同图固定人类参考的胜负判断。当前实现明确选每个image/trial参考系统排序后 `reference_index` 对应caption，在整个n候选内共享；这不是对原论文参考抽样代码的未经核实假设。Top10/200–209/1000–1009和Electronic Sheep high/low参考组分别预先准备。

对图片i、trial t，c是严格胜出的候选数：

`p_it(k) = 1 - C(n-c,k)/C(n,k)`。

平局不是严格胜出，记失败；无法判断不强制记失败，产生下界c_known和上界c_known+u。每trial先计算，再在图片内平均，最后图片宏平均；不能把25个候选直接合并为一次n=25。公式本身是在n个已评估候选中无放回抽取k个的至少一次成功概率；不能解释成自动挑出的最佳caption品质。

两方法对同一参考、同一图片时，脚本提供Pass@k差值、图片配对bootstrap区间和对零差值的sign-flip检验，并对这些差值端点作Holm校正。单一方法Pass@k不做“是否超过50%”检验；该阈值没有普适含义。

当前提示、镜像、平局规则与原评审器均有显式设计差异，报告 `canonical_reproduction=false`。HOMER正文与Appendix B.8的评审人数/总分数存在冲突，复现前须核对最终camera-ready与官方代码的具体commit，不能任选一个数字。

## 轨道C：Humor in AI风格适配

每组10条caption。Group Overall评价整体质量，Group Best评价组内最好的一条。原论文两端点还使用不同judge/输入：GPT-4-Turbo + human descriptions，以及GPT-4o vision + images，提示包括5-shot例子。本项目提供统一图像输入的适配，暂未内置原始5-shot prompt。

要比较论文历史数字，必须匹配91 held-out cartoons、参考rank组、候选10条、提示、judge snapshot、输入模态和抽样；否则重跑所有基线，报告“adapted evaluation”。历史论文均值不能和我们的单次均值做配对显著性检验。

## 推断、缺失和样本量

主置信区间按独立图片重采样，默认10,000次；它条件于当前评审panel，不能直接推广到所有新评审。重复session/评审/seed的相关性不靠增大分母消失。若需新受众泛化，进一步使用图片与评审交叉随机效应模型，或两维bootstrap。

未决与缺失占原始计划分母：每图分别把未决设0/1产生识别界限，再宏平均。这是缺失假设下的上下界，不是95%置信区间。任何图片不完整时主估计及主CI暂不输出；完整图片均值只以conditional名称提供。

pairwise检验用图片级sign-flip：≤16张枚举，较多图片用Monte Carlo +1校正；这是图片差值对称/可交换假设下的检验。所有同run的pairwise假设做Holm。跨run多参考组/多语言的检验家族需预注册并共同校正，不能挑显著的参考组。

先用独立dev pilot估计图片级方差和成本，再固定主test样本量。独立有界图片分数的保守近似：95%区间半宽5个百分点约需385图；检出偏好率0.55相对0.5、双侧α=.05、80% power的正态粗估约784图。这不是3名评审或200张图就必然有统计功效的承诺；应根据实际聚类方差重新估计。原研究的小样本人评可以作为协议借鉴，不能当充分样本量证明。

## 自动judge与发布门槛

先做人类金标校准，覆盖明显与细微差距、不同参考rank、相同caption和位置交换；校准图与最终test独立。记录agreement、镜像一致性、invalid/abstention、不同受众表现及区间。预注册通过阈值，例如agreement下限与可接受的位置不一致率；这些是项目选择，不是论文保证。

Bedrock runner仅显式 `--execute` 才调用，逐项限额、无自动重试，发送真实image bytes并验证SHA，保存model/prompt/image/hash/usage。`calibration_id=UNVALIDATED`时只能用于探索，不得把自动判断当人类真值。当前runner只支持图像converse输入；重复运行同一个temperature0模型不算多个独立judge。

UI是本地浏览器保存/导出工具，不是带登录和集中数据库的众包平台。`?mode=review`隐藏研究者页面，不能当服务端权限系统。生产评审部署仅包含生成的public目录；原漫画版权、密钥、映射、人类身份数据不进入GitHub仓库。演示图为原创程序绘图，不含真实benchmark图。

## 参考

- [Humor in AI, NeurIPS 2024](https://arxiv.org/abs/2406.10522)
- [HOMER, ICLR 2026](https://arxiv.org/abs/2602.06423)
- [IRCoT, Findings of NAACL 2024](https://aclanthology.org/2024.findings-naacl.152/)
- [OxfordTVG-HIC, ICCV 2023](https://arxiv.org/abs/2307.11636)
- [Zheng et al., Judging LLM-as-a-Judge, NeurIPS 2023](https://arxiv.org/abs/2306.05685)
- [Chen et al., Evaluating Large Language Models Trained on Code, 2021：pass@k estimator](https://arxiv.org/abs/2107.03374)
- [Dror et al., The Hitchhiker's Guide to Testing Statistical Significance in NLP, ACL 2018](https://aclanthology.org/P18-1128/)

最后三篇支持评估偏差/估计/推断的设计背景，不是图像幽默生成方法。
# 正式论文结论的补充要求

本协议的旧 consistency-filter 模式用于探索；正式主实验须使用固定人工面板、保留换位分歧，并遵循 [确认性评估协议](CONFIRMATORY_PROTOCOL_ZH.md)。`register` / `confirm` 提供预定比较族的保守同时下界。历史论文分数不得作为同条件显著优势的证据；注册时间和数据/基线真实性需要外部审查。
