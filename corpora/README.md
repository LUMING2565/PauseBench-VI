# 公开数据选型与归属

|候选|适用性|处理|
|---|---|---|
|[Google FLEURS](https://huggingface.co/datasets/google/fleurs) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)|越南语朗读，有音频和转写|选用 vi_vn / validation 顺序前 60 行，按去首尾空白后的原文哈希保留每组首条，共 53 条|
|[VIVOS](https://huggingface.co/datasets/SEACrowd/vivos) · CC BY-SA 4.0|可作后续录音对照|本轮不混入多种采集条件|
|[PhoAudiobook](https://huggingface.co/datasets/thivux/phoaudiobook)|长篇朗读，须同意访问条件，限制再分发|未下载|

出处：Conneau et al., [FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech](https://arxiv.org/abs/2205.12446), 2022, Google。使用 HF 数据集浏览接口返回的单声道 16 kHz 浮点 WAV。受控处理包括去重、插入数字零、叠加白噪声和统计。原作者未背书本项目。

仓库仅含清单、索引及派生测量，不提交原始语音、签名链接或转写。运行 python -m corpora.fetch 写入 .cache；来源字节变化时停止，需核对音频格式和清单。demo/audio 全部为自建模板通过 [eSpeak NG](https://github.com/espeak-ng/espeak-ng) 生成的语音。
