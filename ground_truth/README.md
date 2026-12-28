# GT 分层与可追溯性

|等级|来源|允许回答的问题|
|---|---|---|
|模板 Silver|benchmark/silver.jsonl|目标边界和保护字段的初始假设|
|编辑 GT|events.jsonl|何处被插入了多长的数字零|
|人工 Gold|private/gold.jsonl，当前 0 条|听者是否认为该边界有问题|

events.jsonl 由 experiments/train.py 产生。id 前缀 FL 对应 corpora/manifest.json 的 index。其余为 A 版音频。sr 为采样率，start 和 inserted 均为采样点，正例区间 [start,start+inserted)，配对原音 inserted=0。每条 4 个位置和 4 份对照。原音在该位置仍可能有自然静音，因此误报指编辑检测定义下的误报。

trials.jsonl 是旧版固定位置回归，用毫秒计时。含 pred 和 hit，为便于追溯保留；不可将预测当作 GT，也不要合并两个实验计算样本量。

[build.py](build.py) 仅合并两份独立人工记录。一致且非 unsure 时入选，其他情况需要第三方有效裁决。缺少任一首轮记录不能入选。κ 在已双标交集计算，包含 unsure。整句所有边界均有结论才进入人机对比。任一非 ok 标记视为应复核，与机器是否发出任意告警比较。当前无人工数据，禁止推断人机一致率。
