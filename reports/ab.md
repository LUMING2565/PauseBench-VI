# PauseBench-VI · 标点干预实验

同一 eSpeak NG vi 音色，A 为缺少目标逗号或槽内误加逗号的压力输入，B 恢复模板标点。通过指没有触发规则。每格为通过条数。

|场景|开发 A|开发 B|留出 A|留出 B|留出总数|
|---|---:|---:|---:|---:|---:|
|问候|0|20|0|10|10|
|金额|0|30|0|10|10|
|专名|0|20|0|10|10|
|日期时间|0|20|0|10|10|
|复合长句|0|29|0|10|10|
|条件句|0|19|0|10|10|
|列举|0|19|0|10|10|
|变量|0|19|0|10|10|
|标点扰动|0|10|0|10|10|
|复杂边界|0|10|0|9|10|
|合计|0|196|0|99|100|

A 留出集告警（可重叠） Counter({'未检出目标静音': 87, '字段断裂': 11, '目标偏短': 3, '对齐待查': 1})

B 留出集告警（可重叠） Counter({'字段断裂': 1})

## 注入定位验证

每档 100 次。仅评价指定位置，起止误差均不超过 40 ms 计命中。MAE 只统计命中项。

|注入 ms|命中|MAE ms|
|---|---:|---:|
|100|93|12.74|
|300|89|12.03|
|500|93|8.81|
|1000|88|12.72|

正例定位 363/400，同位置原音对照命中 11/400。双端定位召回率 90.8%。另按起点 ±40 ms 判别是否注入，Precision 97.19%，Recall 95.00%，F1 96.08%。

## 回归案例 · A → B

VI-03-00 Rất vui được hỗ trợ bạn Minh Anh, bạn cần tư vấn dịch vụ nào?  0 ms ['未检出目标静音'] → 180 ms []

VI-07-00 Chúng tôi đã hoàn lại hai mươi nghìn đồng, bạn vui lòng kiểm tra tài khoản.  0 ms ['未检出目标静音'] → 169 ms []

VI-10-00 Để tìm cửa hàng tại Hà Nội, vui lòng nhập tên phường.  0 ms ['未检出目标静音'] → 159 ms []

VI-13-00 Sau tám giờ sáng, hệ thống sẽ tự động cập nhật.  0 ms ['未检出目标静音'] → 159 ms []

VI-17-00 Theo thông tin giao dịch mà chúng tôi vừa kiểm tra trên hệ thống, khoản thanh toán hai mươi nghìn đồng đã được ghi nhận thành công.  0 ms ['未检出目标静音'] → 159 ms []

VI-20-00 Nếu địa chỉ nhận hàng ở Hà Nội, bạn sẽ được miễn phí vận chuyển.  0 ms ['未检出目标静音'] → 170 ms []

VI-23-00 Vui lòng kiểm tra tên người nhận Minh Anh, địa chỉ và số điện thoại, sau đó nhấn xác nhận.  0 ms ['未检出目标静音'] → 150 ms []

VI-26-00 Điểm nhận hàng của bạn là Hà Nội, bạn có muốn thay đổi không?  0 ms ['未检出目标静音'] → 170 ms []

VI-28-00 Xin lỗi bạn Minh Anh, tôi chưa nghe rõ.  190 ms ['字段断裂'] → 199 ms []

VI-30-00 Bạn muốn hủy yêu cầu đổi sang gói cơ bản, hay hủy cả dịch vụ?  0 ms ['未检出目标静音'] → 160 ms []