# Humor Caption Judgement

图像幽默caption的文献评估对比、可复现评估脚本与浏览器盲评工作台。网页中只有原创演示图与虚构caption；没有冒充真实实验的评分或排行榜。

**与生成方法无关**：只需提供原图、最终 caption 与来源记录，任何模型、训练或推理方法均可接入。`proposed` / `baseline` 是匿名系统标识，不代表某种架构。正式评分不读取推理过程，也不要求实现特定组件。

正式注册新增数据清单准入检查：

```bash
python -m humor_judgement.cli audit-data --inventory inventory.jsonl --out split_audit.json
python -m humor_judgement.cli prepare --generations generations.jsonl --config study.json --split-audit split_audit.json --out runs/test
```

清单须包括测试图像和实际使用的非测试图像，每行 `dataset/split/image_id/image_path`。跨划分同一文件即使改名也会被拦截，评估图像须与清单完全匹配。网站可导入审计报告；近重复、清单遗漏和外部模型预训练暴露明确保留为待核查事项。详细要求见[正式评估协议](docs/CONFIRMATORY_PROTOCOL_ZH.md)。

使用正式配置前，可先按开发集估计的效应规划工作量：

```bash
python -m humor_judgement.cli plan --config study.json --spec study_spec.json --expected-preference 0.65 --power 0.8 --out planning.json
```

这里的 0.65 是规划假设，不是实验结果。`planning.json` 可在网站导入分析报告处查看；输出含独立图像数、评分次数及成立条件。评审诊断保留缺失与分歧，不能据此挑选有利面板。

研究记录截至 **2026-12-18**。覆盖漫画、照片、meme、大喜利、幽默风格caption，GIF和人机协作另标记。文献库保留证据状态与未核实字段，不宣称已穷尽全球全部论文。

## 阅读与预览

### 发送给评审：可双击打开的单文件网站

```bash
python -m humor_judgement.cli export-review --public runs/test/public --out review.html
```

将 `review.html` 发给对应评审，使用现代浏览器打开，填写研究者分配的评审编号，看到图像后评分，完成后导出 JSON 返回。它内置匿名任务、图片和网页资源，不需要服务器或网络；不会打包私有映射、manifest 或 API 密钥。原始 packet 哈希不变，导出的评分可直接交给 `analyze`。

文件默认上限 64 MiB，超限会拒绝导出；可用 `--max-mib` 调整。大规模研究建议部署 public 目录，或在预注册阶段规划分批流程，不能事后选择只评有利图片。HTML 中含有图像和 caption，应仅分发给获准评审；不要发送整个 run 目录。离线文件的浏览器存储行为可能因浏览器或文件位置不同而变化，务必及时导出 JSON；恢复功能可重新导入备份。评审模式是界面约束，不是身份认证。

示例：`python -m humor_judgement.cli export-review --public web --out demo-review.html` 仅导出演示任务。

### 在线部署

GitHub Pages 尚需仓库管理员首次启用：进入仓库 **Settings → Pages → Build and deployment → Source → GitHub Actions**，再到 **Actions → Deploy workbench → Run workflow**。工作流已备好；只有部署成功并实际验证后才能将地址作为评审入口。不要把源码仓库地址当网站地址。

### 研究者本地工作台

- [逐篇评估对比](research/EVALUATION_MATRIX_ZH.md) / [CSV](research/evaluation_matrix.csv) / [BibTeX](research/references.bib)
- [最终评估方案、数学定义和限制](docs/EVALUATION_PROTOCOL_ZH.md)
- [检索范围、查询与未完成提取记录](research/SEARCH_LOG.md)
- [网页源码](web/index.html)

运行网站无需Node或安装依赖：

```bash
python3.12 -m http.server 8080 --bind 127.0.0.1 --directory web
```

浏览器打开 `http://127.0.0.1:8080`。远程服务器通过SSH转发后打开本机端口：`ssh -L 8080:127.0.0.1:8080 USER@HOST`。不要直接双击HTML：浏览器的本地文件限制会阻止JSON加载。

网站含评估概览、匿名盲评、文献筛选、评估设计。选填评分、逐项判断、按packet和rater独立保存、恢复及JSON导出均在本浏览器执行。原图未加载时禁止投票。`?mode=review`只显示盲评界面，是显示模式而非安全认证。

## 三种评估轨道，四种执行模式

| 轨道 | 配置protocol | 含义 |
|---|---|---|
| 统一人工主比较 | `pairwise` | 同图、同seed、同预算，偏好胜1/平0.5/负0 |
| HOMER风格适配 | `homer_passk` | 每图5候选×5trials，固定人类参考，Pass@1/3/5 |
| Humor in AI风格适配 | `group_overall` | 两组各10caption的整体质量 |
| 同上，独立端点 | `group_best` | 比较两组中各自的最佳caption |

**这些是显式适配，不是未经核实的原论文复现。** 原始judge、5-shot prompt、输入模态、参考抽样和tie规则未全部复刻。最终比较应在同一配置下重跑所有基线；不能将不同论文的历史百分比拼成排行榜。

## 评估脚本

Python ≥3.10；核心仅用标准库：

```bash
python3.12 -m pip install -e .
humor-judge --help
```

也可不安装，直接在仓库根目录执行 `python3.12 -m humor_judgement.cli`。

`generations.jsonl` 每行一个预先生成的候选，示例：

```json
{"image_id":"nycc_001","system_id":"proposed","trial":0,"seed":42,"caption":"Your actual caption.","valid":true,"image_path":"/path/to/cartoon.jpg","dataset":"nycc-fixed-test","split":"test","language":"en","culture":"NYCC English-reading audience"}
```

同一run内每个image×system×trial恰有n个候选，所有系统seed集合相同；不同模态/语言/文化分run。失败填 `valid:false` 且保留记录。`image_path`须指向存在的文件；同图必须相同字节。

1. 复制 `configs/pairwise.json` 或其他模板；填实际model revision、prompt SHA和采样参数。非demo run若含 `FILL_ME` 会被拒绝。把完整train/dev图像ID列表存为JSON数组。
2. 建立固定packet：

```bash
humor-judge prepare --generations generations.jsonl --config my_config.json \
  --forbidden-images train_dev_ids.json --out runs/final
humor-judge workbench --run runs/final
python3.12 -m http.server 8080 --bind 127.0.0.1 --directory runs/final/public
```

只部署 `runs/final/public`。`private_mapping.json` 和 `manifest.json` 必须留在可信机器，不能让评审看到。正式研究还需检查图像近重复、可能的预训练污染，以及caption里是否自报方法身份。工具生成的opaque ID不承担自动清除caption内容中方法泄漏的功能。

3. 各独立评审填写不同编号、完成两次顺序view并导出；组织者安排镜像间隔。收集全部文件后：

```bash
humor-judge analyze --run runs/final \
  --ratings human-01.json human-02.json human-03.json \
  --bootstrap 10000 --out runs/final/report.json
```

在概览导入report查看主结果。缺失/人数不足/镜像不一致不会变成胜出；主估计在不完整时显示null，并提供最好/最坏界限。CI按图片bootstrap，条件于当前panel。Pass@k同参考的方法差值另在 `paired_passk_differences` 中，四维补评分在 `descriptive_scores` 中。重复rating被拒绝，不做静默覆盖。

## 可选：Sydney Bedrock自动评审

凭证使用AWS标准环境变量、profile或实例role；不需要把任何key放进仓库或网页。安装可选依赖 `pip install -e '.[bedrock]'`。

```bash
# Dry-run，不发生模型调用；model替换为你账号实际可用的inference profile。
python3.12 scripts/judge_bedrock.py --public runs/final/public \
  --model YOUR_MODEL_ID --region ap-southeast-2 \
  --max-requests 16 --out runs/final/llm.jsonl

# 加 --execute 才调用；使用独立校准集后填calibration-id。
python3.12 scripts/judge_bedrock.py --public runs/final/public \
  --model YOUR_MODEL_ID --region ap-southeast-2 --rater-id llm-01 \
  --calibration-id YOUR_CALIBRATION_RECORD --max-requests 16 \
  --out runs/final/llm.jsonl --execute
```

发送真实图像bytes，记录prompt/image SHA、model、usage，逐项追加journal；不自动重试失败请求。输出JSONL可直接交给analyze；失败请求保留为未决单元。多次调用相同模型不算多名独立评审。尚未通过独立人工校准的LLM结果只能用于探索，不能取代人工主结果。

## 验证与发布

```bash
python3.12 -m unittest discover -s tests -v
node --check web/app.js
python3.12 scripts/export_literature.py
```

`scripts/browser_smoke.py` 使用可选Playwright测试真实浏览器交互、导出、刷新恢复、论文筛选、researcher report及手机布局。核心运行不依赖Playwright。

GitHub Actions在push时运行核心检查并上传网站artifact。另提供手动 `Deploy workbench` 工作流：先在仓库 Settings → Pages 选择 GitHub Actions，然后运行该workflow。尚无成功deployment记录时，不把推测的Pages地址当成已上线网站。

网站没有登录、服务器数据库或多人实时同步；每名评审导出的文件才是分析输入。真实benchmark图像不随源码分发；演示绘图由 `scripts/make_demo.py` 从零生成。源码MIT，原创demo图CC0；论文及benchmark图片保持各自版权。

## 主要论文依据

- [HOMER / ICLR 2026](https://arxiv.org/abs/2602.06423)：Pass@k、分rank参考、人评。
- [Humor in AI / NeurIPS 2024](https://arxiv.org/abs/2406.10522)：十候选Group Overall / Best Pick。
- [OxfordTVG-HIC / ICCV 2023](https://arxiv.org/abs/2307.11636)：learned humor/benign、fluency/diversity，与参考重叠指标的局限。
- [IRCoT / Findings of NAACL 2024](https://aclanthology.org/2024.findings-naacl.152/)：内容特异性与人工幽默评价分开。
- [LLM-as-a-Judge / NeurIPS 2023](https://arxiv.org/abs/2306.05685)：位置等judge偏差。

更多来源、原文定位、证据缺口见逐篇对比表。这里没有声称论文作者使用了本项目全部新增的质控规则。
# Confirmatory scientific evaluation

For publication claims, follow [the confirmatory protocol](docs/CONFIRMATORY_PROTOCOL_ZH.md).
The new `register` / `confirm` commands bind a fixed human panel and the full baseline family,
retain mirror disagreements, and report conservative simultaneous superiority bounds.
Evidence is conditional on externally verified preregistration, independent images and matched baseline reruns.
Existing reports without a fixed panel remain exploratory; higher scores alone do not establish effectiveness.
