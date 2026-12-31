# 参照设置页拆解

本目录是一次完整拆解的落盘，按 2.5 至 2.17 的流程复现。

- `reference.html`：参照物源文件，浏览器可直接打开；`reference.png` 是它 775×922 的截图。
- `colors.json` / `text.json` / `radius.json` / `contrast.json` / `dominant.json`：`scripts/measure.py` 的原始输出，命令与框坐标见 `拆解表.md` 各行。
- `拆解表.md`：按 2.6 六列整理的拆解表，处置=采用／不用／待问，度量等级逐值标注。

复现：对 `reference.png` 按 `拆解表.md` 的框坐标重跑 `scripts/measure.py` 各子命令，应得到同值；两版不一致处记入待复核。
