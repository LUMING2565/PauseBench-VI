# 两条独立听评流程

### 1. A/B 偏好

按 [Rubric 末节](../rubrics/README.md) 生成两套随机编号音频，评审独立填写。统计偏好与 κ。此任务不产生边界标签。

### 2. 边界判断

运行 python -m ground_truth.build prepare。private/r1.csv 和 r2.csv 各含 2866 行。每位越南语母语评审只看自己的任务表和对应音频，按 id、variant 在 demo/audio 找到 WAV，避免查看 Demo 评分和另一人的标签。A/B 编号未随机，边界任务可能受顺序影响。听完整句，复述关键字段，再听竖线位置。每行只判一道边界。

Hãy nghe cả câu và nhắc lại tên, số tiền hoặc ngày tháng nếu có. Đánh giá vị trí có dấu |. Ghi nhãn và giải thích ngắn gọn bằng tiếng Việt. Nếu không chắc, chọn unsure.

|label|越南语提示|判定|
|---|---|---|
|ok|Chấp nhận được|连读或停顿均可接受|
|missing|Thiếu chỗ ngắt|单元混淆且无有效分界|
|extra|Ngắt sai chỗ|不适当切断语义单元|
|long|Ngắt quá lâu|位置合理但等待明显过长|
|short|Ngắt quá ngắn|边界已有但不足以区分|
|unsure|Không chắc|听不清、读法争议或无法定位|

reason 必填，建议记录时间、复述、严重度与依据。位置与时长冲突优先判位置。没有静音但音节延长足以分界可判 ok。先用开发样本讨论两个正例和两个反例，再独立完成留出题。保留原表，禁止自动覆盖分歧。

运行 python -m ground_truth.build merge。第三位专家将 disputes.csv 中裁决的行填入 expert.csv，复跑 merge。结果留在 private/，公开前须取得授权并去标识。
