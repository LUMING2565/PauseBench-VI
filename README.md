# PauseBench-VI
**越南语客服 TTS 停顿评测与回归实验** · Vietnamese customer-service speech synthesis

客服模板拼接时，一个逗号放在客户姓名中间，会让听者听错名字吗？本项目先定位异常静音，再把需要语言判断的片段送给听者。  
[项目目标](docs/design.md) · [试听 A](demo/audio/VI-28-00A.wav) · [试听 B](demo/audio/VI-28-00B.wav) · [实验结论](reports/README.md) · [复现步骤](#复现)

|题库|配对语音|独立公开文本|声学实验记录|已确认人工边界|
|---:|---:|---:|---:|---:|
|300 条 · 10 类|600 WAV|53 条|2,824 条含对照|0|

### 从一个 Bad Case 开始

|VI-28-00|合成输入|目标静音|姓名内部|
|---|---|---:|---|
|A|Xin lỗi bạn Minh, Anh, tôi chưa nghe rõ.|190 ms|888–1028 ms 触发告警|
|B|Xin lỗi bạn Minh Anh, tôi chưa nghe rõ.|199 ms|未触发|

两句在姓名之后都出现了静音。只检查那一处会漏掉 A 的问题。规则把姓名内的 140 ms 低能量段交给评审员，是否影响理解由听者决定。另一个案例 [VI-30-04](demo/audio/VI-30-04B.wav) 在修复后仍告警，说明需要防范辅音闭塞造成误报。

```mermaid
flowchart LR
  A[客服模板] --> B[分组题库] --> C[同音色 A/B]
  D[FLEURS 朗读] --> E[注入与同位置对照]
  C --> E --> F[声学 GT] --> G[训练与外部验证]
  C --> H[双人听评与仲裁] --> I[人工 Gold 待采集]
  C --> J[声学与边界 Judge]
  K[Rubric] --> H
  K --> J
  J --> L[回归报告]
  I --> L
  G --> L
```

## 仓库导航

|模块|输入与产物|
|---|---|
|[目标与判定](docs/design.md)|业务假设、指标、上线限制|
|[benchmark](benchmark/)|模板、字段、A/B 题库、固定分组|
|[corpora](corpora/)|公开数据选型、下载器、校验清单|
|[tts](tts/voice.py)|eSpeak NG vi 合成、词事件|
|[annotation](annotation/)|越南语标注说明、双盲偏好任务生成|
|[rubrics](rubrics/)|声学阈值、风险等级与例外|
|[ground_truth](ground_truth/)|注入事件真值、双人标签合并与仲裁|
|[judge](judge/)|检测、对齐、告警、单条 CLI|
|[experiments](experiments/)|批评测、参数搜索、噪声压力测试|
|[reports](reports/)|A/B、误报漏报、模型选择记录|
|[demo](demo/)|下载后用浏览器打开 index.html，试听、跳转、导出|
|[tests](tests/)|数据泄漏、音频完整性、仲裁与 GT 配对检查|

## 复现

[下载完整源码和试听音频](https://github.com/LUMING2565/PauseBench-VI/archive/refs/heads/main.zip)。解压后直接打开 demo/index.html，无须联网。代码在 Windows x64、Python 3.14 测试。以下命令从仓库根目录执行，建议使用虚拟环境。

~~~sh
python -m pip install -r requirements.txt
python -m unittest
python -m judge demo/audio/VI-28-00A.wav --metadata judge/example.json
python -m ground_truth.build prepare
~~~

重新生成实验会覆盖对应产物。全量流程需要 curl 和联网下载 FLEURS。保留 --all 以生成所有音频。

~~~sh
python -m experiments.run --all
python -m corpora.fetch
python -m experiments.train
python -m experiments.noise
python -m unittest
~~~

**结论**　干净合成测试的静音起点 F1 从 0.9621 提高至 0.9700。35 dB 加噪外部测试中，拟合配置降至 0.1565，原配置为 0.9621。因此保留原配置。静音检测、规则通过和听者偏好分别报告。

**English.** A reproducible Vietnamese pause benchmark with template-held-out evaluation, controlled silence injection, external FLEURS recordings and an annotation workflow. Open demo/index.html locally. Acoustic GT measures edits, not perceived quality. Human evaluation is pending. See [source attribution](corpora/README.md).
