# 八足机械蜘蛛 · ARACHNE 02

八条腿分成两组，交替完成支撑和摆动。把输入轴设为 60 转/分，一个周期正好 1 秒；在这个运动学模型中，足垫最高离地约 18.9 mm。

**[下载完整项目 ZIP](https://github.com/zhangjixiong/arachne-eight-legged-spider/releases/download/v1.0.0/ARACHNE_02_full.zip)** · [44 秒竖屏讲解](https://github.com/zhangjixiong/arachne-eight-legged-spider/releases/download/v1.0.0/ARACHNE_02_XHS.mp4) · [下载 STEP 模型](https://github.com/zhangjixiong/arachne-eight-legged-spider/releases/download/v1.0.0/ARACHNE_02.step) · [分析报告](ARACHNE_02.pdf)

![八足机械蜘蛛交替步态动画预览](preview.webp)

## 怎么看

- **看步态**：用 Blender 打开 `ARACHNE_02.blend`，在视图中按空格播放。120 帧展示 4 个周期。
- **看结构**：[整机](hero.png) · [传动特写](drive.png) · [爆炸图](exploded.png)。`ARACHNE_02.step` 是毫米制静态模型，含 364 个实体。
- **看数据**：`cycle.csv` 按输入轴每 0.25° 记录一次；`metrics.json` 给出抬足高度、机身起伏和支撑期滑移。复算入口是 `src/kin.py`，依赖见 `src/requirements.txt`。
- **看视频**：`ARACHNE_02_clean.mp4` 为 12 秒横屏无字无声版。44 秒讲解版和 STEP 在上方完整 ZIP 和 [Releases](https://github.com/zhangjixiong/arachne-eight-legged-spider/releases/tag/v1.0.0) 中，GitHub 的 Code → Download ZIP 不含这两个文件。

完整操作步骤见 [使用说明](使用说明.txt)。

这是运动学概念模型，机身位移按几何约束设定，并未模拟真实地面接触力。未做实物、承载或寿命测试；STEP 不能直接作为生产图纸。
