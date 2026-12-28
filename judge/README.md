# Judge 接口

~~~sh
python -m judge demo/audio/VI-28-00A.wav
python -m judge demo/audio/VI-28-00A.wav --metadata judge/example.json
~~~

前者对单声道 PCM16 仅输出内部静音起止毫秒。后者需 22050 Hz，传入 [示例](example.json) 格式，events 每项为零基 Unicode 字符位置和词起始毫秒。A 为转写，slot 为保护字段，target 为目标前单元数。事件来自合成器，未对任意外部音频执行强制对齐。

[检测器](acoustic.py) 先计算 RMS，再按结束时间到最近后词事件的距离定位。相距超过 90 ms 时拒绝定位。没有可靠时间戳时不应将此结果解释为语义错误。返回 ms、gaps、flags、risk，详见 [阈值](../rubrics/rules.json)。ms=0 表示未检出。flags 可同时存在；risk 为复核优先级。

fitted.json 是参数搜索候选，可通过 detect(x,sr,cfg) 加载。仅实验调用。默认 CLI 和 Demo 保留稳健性较好的原参数。
