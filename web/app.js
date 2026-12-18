"use strict";
const $ = id => document.getElementById(id);
const state = {packet:null, literature:null, index:0, ratings:{}, assets:new Map(), imageReady:false};
const labels = {overview:"评估概览",review:"匿名盲评",papers:"论文与协议",protocol:"评估设计"};
const modes = {pairwise:"单caption成对比较",homer_passk:"逐候选参考比较",group_overall:"整组质量比较",group_best:"组内最佳比较"};
const dimensions = {humor:"幽默",grounding:"贴图",originality:"原创性",fluency:"流畅度"};
const reviewOnly = new URLSearchParams(location.search).get("mode") === "review";
if (reviewOnly) document.body.classList.add("review-only");
function node(tag, text, className){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(className)n.className=className;return n;}
function notice(text){$("notice").textContent=text;setTimeout(()=>{$("notice").textContent="";},6500);}
function tab(name){if(reviewOnly&&name!=="review")return;document.querySelectorAll(".page").forEach(x=>x.hidden=x.id!==name);document.querySelectorAll("nav button").forEach(x=>x.classList.toggle("active",x.dataset.tab===name));$("crumb").textContent="研究工作台 / "+labels[name];if(name==="review")renderTask();}
document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>tab(b.dataset.tab));
$("start-review").onclick=()=>tab("review");
function canonical(value){if(Array.isArray(value))return "["+value.map(canonical).join(",")+"]";if(value&&typeof value==="object")return "{"+Object.keys(value).sort().map(k=>JSON.stringify(k)+":"+canonical(value[k])).join(",")+"}";return JSON.stringify(value);}
async function sha(value){const bytes=new TextEncoder().encode(canonical(value));return Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");}
async function loadPacket(packet){
  if(packet.schema!=="hcj.packet.v1"||!Array.isArray(packet.tasks)||!packet.tasks.length)throw Error("评审包schema错误或为空");
  const payload={...packet};delete payload.packet_sha256;if(await sha(payload)!==packet.packet_sha256)throw Error("评审包SHA-256不匹配");
  const ids=new Set();for(const task of packet.tasks){if(ids.has(task.task_id))throw Error("重复task ID");ids.add(task.task_id);if(!/^assets\/[a-zA-Z0-9_-]+\.(png|jpg|jpeg|webp|gif)$/.test(task.image))throw Error("图片必须是assets目录中的本地文件");if(!modes[task.protocol])throw Error("不支持的protocol");for(const side of ["A","B"]){if(!Array.isArray(task[side])||!task[side].length)throw Error("候选组为空");for(const c of task[side])if(typeof c.text!=="string"||typeof c.valid!=="boolean")throw Error("候选格式错误");}}
  state.packet=packet;state.index=0;restoreLocal();$("demo-note").textContent=packet.demo?"演示数据 · 原创示意图和虚构caption，不含实验结果。":"已载入真实评审包 · 请确认独立评审编号，完成后导出。";renderStats();renderTask();
}
function storageKey(){return "hcj:"+state.packet.packet_sha256+":"+$("rater").value.trim();}
function restoreLocal(){try{state.ratings=JSON.parse(localStorage.getItem(storageKey())||"{}");}catch{state.ratings={};notice("无法读取浏览器存储，请及时导出备份。");}}
function save(){try{localStorage.setItem(storageKey(),JSON.stringify(state.ratings));}catch{notice("浏览器保存失败，请立即导出备份。");}renderStats();}
$("rater").onchange=()=>{restoreLocal();renderTask();};
function renderStats(){const p=state.packet;const rated=Object.values(state.ratings).filter(r=>r.winner).length;const values=[[p?new Set(p.tasks.map(t=>t.cluster)).size:"—","独立图像","统计重采样单位"],[p?p.tasks.length:"—","评审任务","含交换顺序的核验"],[rated,"已完成","仅当前评审编号"],[state.literature?state.literature.papers.length:"—","论文记录","含待核实与相邻任务"]];$("stats").replaceChildren(...values.map(([value,title,note])=>{const d=node("div",undefined,"stat");d.append(node("span",title),node("strong",String(value)),node("small",note));return d;}));$("progress").max=p?p.tasks.length:1;$("progress").value=rated;$("progress-label").textContent=p?`${rated} / ${p.tasks.length} 已评审`:"未加载评审包";}
function taskIndices(){if(!state.packet)return [];return state.packet.tasks.map((t,i)=>i).filter(i=>!$("only-pending").checked||!state.ratings[state.packet.tasks[i].task_id]?.winner);}
function navigate(step){const indices=taskIndices();if(!indices.length)return;let at=indices.indexOf(state.index);state.index=indices[Math.min(indices.length-1,Math.max(0,at<0?0:at+step))];renderTask();}
$("next").onclick=()=>navigate(1);$("previous").onclick=()=>navigate(-1);$("only-pending").onchange=()=>{const ids=taskIndices();if(ids.length&&!ids.includes(state.index))state.index=ids[0];renderTask();};
function candidateCard(task, side, rating){const card=node("article",undefined,"caption-card");card.append(node("span","候选 "+side,"caption-label"));const group=task[side];if(group.length===1){card.append(node("p",group[0].text||"（生成失败）","caption-text"));}else{const list=node("ol");group.forEach(c=>list.append(node("li",c.text||"（生成失败）","caption-text")));card.append(list);}if(group.some(c=>!c.valid))card.append(node("p","包含无效生成；请保留，不要跳过。","invalid"));const fieldset=node("details");fieldset.append(node("summary","补充评分（可选，1–5分）"));const scores=node("div",undefined,"score-grid");for(const [key,label]of Object.entries(dimensions)){const wrap=node("label",label);const select=node("select");select.setAttribute("aria-label",side+" "+label);for(const [v,t]of [["","未评"],...[1,2,3,4,5].map(i=>[String(i),String(i)])]){const option=node("option",t);option.value=v;select.append(option);}select.value=String(rating?.scores?.[side]?.[key]||"");select.onchange=()=>{if(!requireRater())return;const r=getRating(task);r.scores[side]??={};if(select.value)r.scores[side][key]=Number(select.value);else delete r.scores[side][key];save();};wrap.append(select);scores.append(wrap);}fieldset.append(scores);card.append(fieldset);return card;}
function requireRater(){if(!$("rater").value.trim()){notice("请先填写独立评审编号。");$("rater").focus();return false;}return true;}
function getRating(task){return state.ratings[task.task_id]??= {task_id:task.task_id,rater_id:$("rater").value.trim(),packet_sha256:state.packet.packet_sha256,scores:{},reason:""};}
function renderTask(){const host=$("task-view");host.replaceChildren();renderStats();if(!state.packet){host.append(node("p","请先载入评审包。","empty"));return;}const indices=taskIndices();if(!indices.length){host.append(node("p","这一轮评审已完成，请导出备份。","empty"));return;}if(!indices.includes(state.index))state.index=indices[0];const task=state.packet.tasks[state.index],rating=state.ratings[task.task_id];state.imageReady=false;const stage=node("div",undefined,"image-stage");const image=node("img");image.alt="用于幽默caption评审的图像";image.src=state.assets.get(task.image.split("/").pop())||task.image;const imageError=node("p","图片未加载。请通过“评估概览 → 选择图片文件夹”选择对应assets；看到原图后才能评价。","image-error");imageError.hidden=true;image.onload=()=>{state.imageReady=true;host.querySelectorAll(".vote-buttons button").forEach(b=>b.disabled=false);};image.onerror=()=>{image.hidden=true;imageError.hidden=false;};stage.append(image,imageError);host.append(stage,node("p",`${modes[task.protocol]} · ${task.language} · ${task.culture} · ${task.task_id.slice(0,8)}`,"task-meta"));const pair=node("div",undefined,"caption-pair");pair.append(candidateCard(task,"A",rating),candidateCard(task,"B",rating));host.append(pair);const judgement=node("div",undefined,"judgement");judgement.append(node("h2",task.protocol==="group_overall"?"哪组的整体幽默质量更高？":task.protocol==="group_best"?"哪组包含更好笑的最佳caption？":"哪条caption更好笑？"));const votes=node("div",undefined,"vote-buttons");for(const [value,label]of [["A","A 更好"],["B","B 更好"],["tie","平局"],["unjudgeable","无法判断"]]){const button=node("button",label);button.disabled=true;button.classList.toggle("selected",rating?.winner===value);button.onclick=()=>{if(!requireRater()||!state.imageReady)return;const r=getRating(task);r.winner=value;r.timestamp=new Date().toISOString();save();renderTask();};votes.append(button);}const reason=node("textarea");reason.placeholder="可选：简短说明与图像有关的判断依据。不要填写身份信息。";reason.setAttribute("aria-label","判断依据");reason.value=rating?.reason||"";reason.onchange=()=>{if(!requireRater())return;getRating(task).reason=reason.value;save();};judgement.append(votes,reason);host.append(judgement);$("task-position").textContent=`${indices.indexOf(state.index)+1} / ${indices.length}`;$("previous").disabled=indices.indexOf(state.index)===0;$("next").disabled=indices.indexOf(state.index)===indices.length-1;}
function download(name,value){const blob=new Blob([JSON.stringify(value,null,2)],{type:"application/json"});const url=URL.createObjectURL(blob);const a=node("a");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
$("export-ratings").onclick=()=>{if(!state.packet||!requireRater())return;download("ratings-"+$("rater").value.trim().replace(/[^a-zA-Z0-9_-]/g,"_")+".json",{schema:"hcj.ratings.v1",packet_sha256:state.packet.packet_sha256,ratings:Object.values(state.ratings).filter(r=>r.winner)});};
function onFile(id,callback){$(id).onchange=async e=>{try{if(e.target.files[0])await callback(JSON.parse(await e.target.files[0].text()));}catch(err){notice(err.message);}finally{e.target.value="";}};}
onFile("packet-input",loadPacket);onFile("report-input",async value=>{
 if(value.schema==="hcj.split_audit.v1")return renderSplitAudit(value);
 if(value.schema==="hcj.confirmatory.v1")return renderConfirmatory(value);
 if(value.schema==="hcj.plan.v1")return renderPlan(value);
 renderReport(value);
 renderIntegrity($("report-panel"),value.data_integrity);
 if(value.rater_diagnostics){const host=$("report-panel");host.append(node("h3","评审诊断（不用于事后筛选）"));for(const [rid,d] of Object.entries(value.rater_diagnostics)){host.append(node("p",`${rid} · 需要评审的单元 ${d.expected_units} · 缺失/无法判断 ${d.missing_or_unjudgeable_units} · 换位分歧 ${d.mirror_disagreement_units} · 可用 ${d.usable_units}`));}host.append(node("p",value.diagnostics_policy,"fine"));}
});
function renderIntegrity(host,integrity){
 host.append(node("h3","数据独立性证据"));
 host.append(node("p",`文件字节重叠检查：${integrity?.exact_overlap_status??"NOT_PROVIDED"} · 近重复检查：${integrity?.near_duplicate_status??"NOT_CHECKED"}`));
 host.append(node("p","仅检查提供的清单。改编码、裁剪、同系列图像及外部模型预训练暴露仍需核查；通过文件哈希检查不等于证明无泄漏。","fine"));
}
async function renderSplitAudit(report){
 if(reviewOnly)throw Error("评审模式不显示私有数据审计");
 const payload={...report};delete payload.audit_sha256;
 if(await sha(payload)!==report.audit_sha256)throw Error("数据审计哈希不匹配");
 const host=$("report-panel");host.replaceChildren(node("h2","数据清单审计"));
 renderIntegrity(host,report);
 host.append(node("p",`清单图像 ${report.unique_inventory_images} · 跨划分相同文件组 ${report.exact_cross_split_groups.length} · 跨划分重复身份组 ${report.reused_identity_groups.length} · 划分内别名组 ${report.within_split_alias_groups.length}`));
 for(const limit of report.limits)host.append(node("p",limit,"fine"));
 notice(report.exact_overlap_status==="passed"?"精确重叠检查通过；近重复仍未核查。":"发现重叠：请先解决，不能进入正式评估。");
}
function renderPlan(report){
 if(reviewOnly)throw Error("评审模式不显示实验规划");
 const host=$("report-panel");host.replaceChildren(node("h2","正式实验的保守样本量规划"));
 host.append(node("p",`独立图像 ${report.independent_images} · 成对比较单元 ${report.comparison_units} · 换位任务 ${report.mirror_tasks} · 最多评分次数 ${report.maximum_rating_decisions}`));
 host.append(node("p",`假设真实偏好率 ${(100*report.expected_true_preference_assumption).toFixed(1)}% · 单项比较目标功效 ${(100*report.target_power_per_comparison).toFixed(1)}% · 观察均值须严格超过 ${(100*report.required_observed_preference_strictly_above).toFixed(1)}%`));
 for(const assumption of report.assumptions)host.append(node("p",assumption,"fine"));
 notice("已载入规划；这是条件化计算，不能预测或保证方法效果。");
}
function renderConfirmatory(report){
 if(reviewOnly)throw Error("评审模式不显示方法信息");
 const host=$("report-panel");host.replaceChildren(node("h2","正式优势分析：有条件的统计证据"));
 renderIntegrity(host,report.data_integrity);
 host.append(node("p",report.status==="conditional_statistical_support"?"全部预定比较达到统计标准；仍须核查下列外部证据。":"证据不足：不能宣称优于全部预定基线。"));
 host.append(node("p",`${report.method} · family α=${report.family_alpha}`,"fine"));
 for(const r of report.results){host.append(node("h3",`${r.left} vs ${r.right}`),node("p",`独立图片 ${r.n_images} · 均值 ${r.estimate===null?"缺失":(100*r.estimate).toFixed(1)+"%"} · 同时单侧下界 ${r.simultaneous_one_sided_lower_bound===null?"不可计算":(100*r.simultaneous_one_sided_lower_bound).toFixed(1)+"%"} · 必须严格超过 ${(100*r.required_preference).toFixed(1)}% · ${r.statistical_criterion_met?"达到标准":"未达到标准"}`));}
 host.append(node("h3","必须独立审查，程序无法证明"));
 for(const check of report.external_checks_required)host.append(node("p",check));
 host.append(node("p",report.scope,"fine"));notice("已载入正式分析；条件成立不等于自动证明方法有效。");
}
onFile("restore-input",data=>{if(!state.packet||!requireRater())return;if(data.packet_sha256!==state.packet.packet_sha256||!Array.isArray(data.ratings))throw Error("评审文件与packet不匹配");const taskIds=new Set(state.packet.tasks.map(t=>t.task_id));for(const r of data.ratings){if(r.rater_id!==$("rater").value.trim()||r.packet_sha256!==state.packet.packet_sha256||!taskIds.has(r.task_id)||!["A","B","tie","unjudgeable"].includes(r.winner))throw Error("评审编号、任务或标签不匹配");if(state.ratings[r.task_id]&&canonical(state.ratings[r.task_id])!==canonical(r))throw Error("已有不同记录，恢复被拒绝；请先导出现有评审并使用新编号检查。");}for(const r of data.ratings)state.ratings[r.task_id]=r;save();renderTask();notice("评审已恢复。");});
$("asset-input").onchange=e=>{for(const file of e.target.files){const old=state.assets.get(file.name);if(old)URL.revokeObjectURL(old);state.assets.set(file.name,URL.createObjectURL(file));}renderTask();notice("图片文件夹已载入。");};
function renderPapers(){if(!state.literature)return;const query=$("paper-search").value.toLowerCase(),family=$("family").value,status=$("evidence").value;const papers=state.literature.papers.filter(p=>(!family||p.family===family)&&(!status||p.status===status)&&JSON.stringify(p).toLowerCase().includes(query));$("paper-count").textContent=`显示 ${papers.length} / ${state.literature.papers.length} 项 · 检索截至 ${state.literature.as_of}`;const cards=papers.sort((a,b)=>b.year-a.year).map(p=>{const card=node("article",undefined,"paper"),head=node("div",undefined,"paper-head"),title=node("div"),link=node("a",p.title);link.href=p.url;link.target="_blank";link.rel="noopener";title.append(node("h3"));title.firstChild.append(link);title.append(node("span",p.year+" · "+p.venue,"metadata"));head.append(title,node("span",{extracted:"已提取评估段",partial:"待补充细节",adjacent:"相邻任务"}[p.status],"tag"));const dl=node("dl");for(const [key,label]of [["dataset","数据"],["metrics","评估方法"],["judge","评审者"]])dl.append(node("dt",label),node("dd",p[key]));const detail=node("details");detail.append(node("summary","统计口径、可比性与原文定位"),node("p","统计："+p.statistics),node("p","限制："+p.limitations),node("p","原文定位："+p.locator,"fine"));card.append(head,dl,detail);return card;});$("paper-list").replaceChildren(...cards);}
for(const id of ["paper-search","family","evidence"])$(id).addEventListener("input",renderPapers);
function renderReport(report){if(reviewOnly)throw Error("评审模式不显示方法信息");if(report.schema!=="hcj.report.v1"||!Array.isArray(report.results))throw Error("不是HCJ分析报告");const host=$("report-panel");host.replaceChildren(node("h2","结果与不确定性"));host.append(node("p",`数据：${report.stratum.dataset} / ${report.stratum.language} / ${report.stratum.culture} · ${report.complete_units}/${report.n_units} 单元完成`));for(const result of report.results){const row=node("div",undefined,"result-row");row.append(node("h3",`${result.left} vs ${result.right}`),node("p",result.endpoint,"fine"));const bar=node("div",undefined,"result-bar");if(result.estimate!==null){const fill=node("span");fill.style.width=(result.estimate*100)+"%";bar.append(fill);}if(result.ci95_image_bootstrap){const ci=node("i");ci.style.left=(result.ci95_image_bootstrap[0]*100)+"%";ci.style.width=Math.max(.4,(result.ci95_image_bootstrap[1]-result.ci95_image_bootstrap[0])*100)+"%";bar.append(ci);}row.append(bar,node("p",result.estimate===null?"未完成：不显示主估计":`估计 ${(result.estimate*100).toFixed(1)}% · 95% CI ${result.ci95_image_bootstrap?result.ci95_image_bootstrap.map(x=>(x*100).toFixed(1)+"%").join(" – "):"图像不足"}`));row.append(node("p",`独立图片 ${result.complete_images}/${result.n_images} · 缺失结果界限 ${result.missing_outcome_bounds.map(x=>(x*100).toFixed(1)+"%").join(" – ")} · Holm p ${result.p_holm??"不适用"}`,"fine"));host.append(row);}host.append(node("p",report.inference,"fine"));notice("统计报告已载入。");}
async function init(){try{const response=await fetch("literature.json");if(!response.ok)throw Error("论文表未加载");state.literature=await response.json();$("scope").textContent=state.literature.scope;renderPapers();}catch(err){notice(err.message);}try{const response=await fetch("packet.json");if(response.ok)await loadPacket(await response.json());else renderStats();}catch(err){notice(err.message+"；请使用HTTP服务打开页面。");renderStats();}if(reviewOnly)tab("review");}
init();
