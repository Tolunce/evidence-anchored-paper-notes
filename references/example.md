# 示例：Attention Is All You Need（真实论文，示例不是正式答案）

> 目的：给 Agent 一个“什么叫合格笔记”的标尺。quote 均来自论文；页码为 PDF 物理页。示例只覆盖部分章节，正式结果要覆盖全部主要章节。

## 1. 论文卡片（好例子）

- **research_question**：能否完全去掉循环/卷积，只用 attention 做序列转换，同时提升质量和并行性？
  - 证据 (p.1)：“We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely.”
- **data**：WMT 2014 EN-DE 约 450 万句对；EN-FR 3600 万句；newstest2014 测试；byte-pair/word-piece 编码。
  - 证据 (p.7)：“We trained on the standard WMT 2014 English-German dataset consisting of about 4.5 million sentence pairs.”
  - 证据 (p.7)：“For English-French, we used the significantly larger WMT 2014 English-French dataset consisting of 36M sentences...”
- **methods**：Encoder/Decoder 各 6 层，d_model=512，8 个 attention heads，Adam（β1=0.9, β2=0.98, ε=1e-9），warmup 4000 步，dropout 0.1，label smoothing 0.1；8×P100 训练。
  - 证据 (p.3)：“The encoder is composed of a stack of N = 6 identical layers.”
  - 证据 (p.5)：“In this work we employ h = 8 parallel attention layers, or heads.”
  - 证据 (p.7)：“We used the Adam optimizer [20] with β1 = 0.9, β2 = 0.98 and ϵ = 10−9.”
- **main_findings**：EN-DE 28.4 BLEU（比此前最好结果 +2 BLEU 以上）；EN-FR 41.8 BLEU；8 GPU 训练 3.5 天，训练成本显著低于此前 SOTA。
  - 证据 (p.1)：“Our model achieves 28.4 BLEU on the WMT 2014 English- to-German translation task, improving over the existing best results, including ensembles, by over 2 BLEU.”
  - 证据 (p.1)：“...our model establishes a new single-model state-of-the-art BLEU score of 41.8 after training for 3.5 days on eight GPUs...”
- **conclusions**：Transformer 是第一个完全基于 attention 的序列转换模型，证明 attention 可以替代循环层。
  - 证据 (p.10)：“In this work, we presented the Transformer, the first sequence transduction model based entirely on attention, replacing the recurrent layers most commonly used in encoder-decoder architectures with multi-headed self-attention.”
- **limitations**：Table 1 显示每层复杂度 O(n²·d)，长序列计算量随 n² 增长；论文没有单独的 Limitations 节，这一条是 reviewer_inferred，不是作者原话。
  - 证据 (p.6)：“Self-Attention O(n2 · d) O(1) O(1)”
- **reproducibility**：代码开源在 tensor2tensor。
  - 证据 (p.10)：“The code we used to train and evaluate our models is available at https://github.com/ tensorflow/tensor2tensor.”

## 2. 章节笔记（好 vs 坏）

### Abstract（好）

**目的**：提出完全基于 attention 的 Transformer，替代 RNN/CNN，提升翻译质量与并行性。  
**方法/结果**：在 WMT 2014 EN-DE 上达到 28.4 BLEU，比此前最好结果（含 ensemble）高 2 BLEU 以上；EN-FR 达到 41.8 BLEU；8 GPU 训练 3.5 天。  
**承接**：摘要先给结论，正文第 3 节展开架构，第 6 节给完整结果。  
**证据**：
- p.1 “We propose a new simple network architecture, the Transformer, based solely on attention mechanisms...”
- p.1 “Our model achieves 28.4 BLEU... by over 2 BLEU.”

### Abstract（坏，不要这样写）

- We propose a new simple network architecture, the Transformer... [p.1]
- Our model achieves 28.4 BLEU... [p.1]

问题：只是把 quote 原样贴出来，没有“目的/方法/结果/承接”的组织，也没有说明数字对应的条件和比较对象。

### 3.2.1 Scaled Dot-Product Attention（好）

**目的**：定义本文使用的 attention 形式，并解释为什么要除以 √dk。  
**方法**：query 与所有 key 做点积、除以 √dk、softmax 得到权重，再加权 value；与 additive attention 对比，点积在 dk 较小时更快/更省空间。  
**结果/条件**：dk 很大时点积幅值变大，softmax 进入梯度极小区域；因此需要 scaling。  
**证据**：
- p.4 “We call our particular attention "Scaled Dot-Product Attention" (Figure 2).”
- p.4 “We suspect that for large values of dk, the dot products grow large in magnitude, pushing the softmax function into regions where it has extremely small gradients...”

### 4 Why Self-Attention（好）

**目的**：从每层复杂度、顺序操作数、最大路径长度三方面比较 self-attention / recurrent / convolutional。  
**结果**：self-attention 每层 O(n²·d)，但顺序操作 O(1)、最大路径 O(1)；recurrent 是 O(n) 顺序操作、O(n) 路径；卷积是 O(log_k n) 路径。  
**限制/条件**：n 大于 d 时，self-attention 的每层复杂度才低于 recurrent；长序列仍是二次成本。  
**证据**：
- p.6 “Self-Attention O(n2 · d) O(1) O(1)”
- p.6 “As noted in Table 1, a self-attention layer connects all positions with a constant number of sequentially executed operations, whereas a recurrent layer requires O(n) sequential operations.”

## 3. 问答（好例子）

**问题**：自注意力的计算复杂度与序列长度是什么关系？

**判定**：supported。  
**答案**：自注意力每层复杂度为 O(n²·d)，其中 n 是序列长度、d 是表示维度；因此计算量随序列长度二次增长。它的优势不在每层复杂度，而在顺序操作数为 O(1)、最大路径长度为 O(1)，因此比 recurrent 更适合并行。  
**证据**：
- p.6 “Self-Attention O(n2 · d) O(1) O(1)”
- p.6 “...a self-attention layer connects all positions with a constant number of sequentially executed operations, whereas a recurrent layer requires O(n) sequential operations.”
**边界**：这是每层复杂度；总成本还取决于层数、batch、d。论文没有给出所有硬件条件下的实测 FLOPs。

## 4. 写笔记的硬规则

1. 每个 section 至少回答：目的、方法/数据/条件、结果（数字+比较）、限制、承接。
2. 不允许把 quote 原样当笔记；quote 放 evidence，正文要改写/组织。
3. 数字必须带条件（数据集、指标、比较对象）；不同条件不合并。
4. 作者没报告的写 `not_reported`；你推断的写 `reviewer_inferred` 并给依据。
5. 每条关键结论至少 1 条 page+quote；没有证据的结论删掉或降级为问题。
