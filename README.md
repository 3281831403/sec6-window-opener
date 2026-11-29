sec6-window-opener
==================

按 HTML 规范对 rel、features 与 opener 的解释，本实现须这样落地：rel 按空白切分、折小写、去重后字典序返回，逗号不是分隔符；features 按逗号切分，特征名折小写，不带等号即真，yes、1、true 为真，no、0、false 为假（均大小写不敏感），纯数字解析为整数、其余保留原串且不抛异常，未知特征须容忍。裁决：rel 含 noopener 或 noreferrer、features 同名特征为真、或打开策略为 same-origin 时切断 opener；noreferrer 并抑制 referrer。目标名折小写去空白后等于 _blank 记为空白目标，仍有 opener 记 blank-opener-risk，仍带 referrer 记 referrer-leak，策略为 same-origin 另记 coop-severs-opener。rel 写大写的 NOOPENER 视同 noopener，target 写 _BLANK 或前后带空格也按小写去空白处理；特征与 rel 顺序不影响结论，非映射参数报错，错误码去重排序。

## 字段表

| 字段 | 取值 |
| --- | --- |
| 所属领域 | 安全 |
| 子方向 | 漏洞检测与攻防 |
| 任务类型 | Bugfix |
| 语言/框架 | Python 3, pytest |
| 环境可复现等级 | 无外部依赖 |