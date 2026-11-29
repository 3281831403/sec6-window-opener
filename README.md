sec6-window-opener
==================

站点里大量 target=_blank 链接把 opener 交给了外部页面：rel 里写成大写 NOOPENER 就不生效，rel 用逗号分隔时被当成分隔符而误判为受保护，features 里大写特征名被忽略，光写 noopener 不带等号不被识别，取值写成 1、true 不被当作真，只写 noreferrer 时 opener 仍然保留，跨源打开策略为 same-origin 时也没有切断 opener，目标写成 _BLANK 或前后带空格时不识别为空白目标，未知特征直接抛异常打断整个解析，noreferrer 挡不住 referrer。契约要求：rel 属性按空白切分、折叠小写、去重后按字典序返回，逗号不是分隔符。features 按逗号切分，特征名折叠小写，不带等号即视为真；取值里 yes、1、true 视为真，no、0、false 视为假（均大小写不敏感），纯数字解析为整数，其余保留原字符串且不得抛异常，未知特征必须容忍。裁决规则：rel 含 noopener 或 noreferrer、features 中同名特征为真、或打开策略为 same-origin 时，opener 被切断；noreferrer 同时意味着切断 opener 并抑制 referrer。目标名折叠小写并去空白后等于 _blank 记为空白目标，此时仍有 opener 记 blank-opener-risk，仍带 referrer 记 referrer-leak；打开策略为 same-origin 时另记 coop-severs-opener。不变量：同一输入重复裁决结果一致；错误码去重排序；特征顺序与 rel 书写顺序不影响结论；传入非映射参数必须报错。

## 字段表

| 字段 | 取值 |
| --- | --- |
| 所属领域 | 安全 |
| 子方向 | 漏洞检测与攻防 |
| 任务类型 | Bugfix |
| 语言/框架 | Python 3, pytest |
| 环境可复现等级 | 无外部依赖 |