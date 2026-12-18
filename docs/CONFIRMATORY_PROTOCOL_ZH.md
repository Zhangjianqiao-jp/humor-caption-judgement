# 能支撑论文结论的评估

## 当前审计结论

现有分数不足以证明 latent 方法有效。跨论文的模型、测试集、评审和采样预算通常不同；历史数字只能作背景。需要在统一测试集上重新运行可复现的基线。HOMER Pass@k、Humor in AI 的整组质量和单条 caption 偏好回答不同问题，不能互换。[1–3]

原分析会剔除换位后不一致的评审；其估计对象受到筛选影响。旧模式保留为探索性分析。正式模式必须指定 `fixed_panel`，对每位评审的两次换位结果先求均值，再对固定名单求均值；意见不一致仍保留，缺失或无法判断则该单元不完整。不得根据测试表现移除评审。重复展示应分场次隔开、随机排序，避免记忆；这需要实验组织，网站不能保证。[4]

## 推荐主实验与消融

1. 冻结开发阶段选择的方法、checkpoint、prompt、生成配置和独立测试图像清单。按漫画系列/来源审计相关性；同图多 seed、多候选和多评审不能增加独立图像数。
2. 主结果：图像上的单条 caption 成对偏好。每个比较、每张图使用相同候选数和预定 seeds，失败输出留在分母。预定有实际意义的优势 δ，例如偏好率超过 0.55；0.05 只是模板值，须在看测试结果前确定。
3. 强基线至少包括相同接收模型的 no-memory、文本计划、原 token embedding；按研究问题加入复现 HOMER 和可运行的同领域强方法。报告模型/图像访问/候选数/选优机制/工具与计算预算。若预算不同，声明比较的是完整系统，同时给出匹配预算实验。
4. latent 机制消融包括随机或打乱 latent、移除对齐和计划内容替换。质量优势本身不能证明 latent 的因果作用。桥接恢复率仅为诊断。
5. 人工主评审至少三位独立且具备目标语言文化能力的评审，身份对作者方法盲化；LLM 评审和 HOMER Pass@k 为单列辅助结果。不得把多个 LLM 调用当独立人群，也不得把单条偏好指标称为 HOMER 原样复现。[1–4]
6. 预定完整比较族、样本量、缺失处理及停止规则，独立存档注册文件和代码哈希。确认性实验只运行一次；若据其结果修改方法，应使用新测试集。新图像集/不同评审面板的重复实验增强外部有效性。[5]

## 程序流程

先复制 `configs/pairwise.json`，补齐 provenance；增加：

```json
"fixed_panel": ["human01", "human02", "human03"],
"min_raters": 3
```

补齐 `configs/confirmatory_spec.json` 的所有说明。样本量 1000 不是功效保证；应依据独立开发集估计效应和变异，在测试前做功效规划。程序采用保守界限，例如单一比较 n=1000 时单侧半径约 0.039；若 δ=.05，观察均值需要超过约 .589 才能通过。增加基线会增大半径。

```bash
python -m humor_judgement.cli prepare --generations generations.jsonl --config study.json --out runs/test --forbidden-images train_dev_ids.json
python -m humor_judgement.cli register --run runs/test --spec study_spec.json --out registration.json
# 在任何测试评审/结果检查前，把 registration.json 的哈希独立存档，如 OSF 注册。
# 再收集完整固定人工面板的评分；网站仅公开 runs/test/public。
python -m humor_judgement.cli analyze --run runs/test --ratings human01.json human02.json human03.json --out report.json
python -m humor_judgement.cli confirm --run runs/test --registration registration.json --report report.json --out confirmatory.json
```

网站“导入分析报告”同时支持 `report.json` 与 `confirmatory.json`。后者显示完整比较族的下界、效应门槛、缺失和外部核查事项。不要把私有注册文件/manifest 上传给盲评者。

## 统计含义与限制

每张独立图像先对固定 seeds/trials 和固定面板求平均，得到 X∈[0,1]。对 m 个预定比较，使用 Hoeffding 单侧下界

`L = max(0, mean(X) - sqrt(log(m/alpha)/(2N)))`。

以 Bonferroni 同时控制整个预定族，只有所有比较完整、满足预定图像数且各 L>0.5+δ 时，程序报告 `conditional_statistical_support`。它在独立图像、有界观测及固定设计条件下成立，保守但不会因所有观察值相同而产生零宽区间。[6] 不以不显著来证明等效或非劣。旧 bootstrap 区间和置换检验仍为辅助探索结果。[5]

哈希只能检测文件变化，不能证明注册时间、人工身份、盲化、数据未泄漏或采样独立性。研究者证据描述均是待审查声明。注册器不连接 OSF，也不验证文献基线实现。修改评分后必须重新分析，并完整说明版本。程序的“有条件支持”不能取代证据审查。

允许的结论示例：在预注册数据分布、给定面板和预算下，相比列出的复现基线，方法的图像宏平均偏好超过预定门槛。不能扩展为“优于所有幽默论文”“所有文化都有效”或“latent 机制已获证明”。目前没有提供正式结果，不能宣称已达成优势。

## 参考论文

1. [HOMER, 2026](https://arxiv.org/abs/2602.06423).
2. [Humor in AI, NeurIPS 2024](https://arxiv.org/abs/2406.10522).
3. [IRCoT, Findings of NAACL 2024](https://aclanthology.org/2024.findings-naacl.152/).
4. [Zheng et al., Judging LLM-as-a-Judge, NeurIPS 2023](https://arxiv.org/abs/2306.05685).
5. [Dror et al., ACL 2018](https://aclanthology.org/P18-1128/).
6. [Hoeffding, JASA 1963](https://doi.org/10.1080/01621459.1963.10500830).
