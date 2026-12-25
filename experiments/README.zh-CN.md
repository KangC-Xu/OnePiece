# 测量与机器学习实验

[English](README.md) · 简体中文 · [返回 OnePiece](../README.zh-CN.md)

测出来的高度差，有多少来自工件，又有多少来自台面倾斜？下面三个独立的 Python 实验使用合成几何数据和 scikit-learn 自带数据集，无需 Qt 或模型权重。

[![先拟合参考面，再测量三个台阶相对于基准的高度](https://cdn.jsdelivr.net/gh/KangC-Xu/OnePiece@df01894/experiments/steps.zh-CN.svg)](steps.zh-CN.svg)

## 复现方法

使用独立的 Python 3.12 环境，从仓库根目录依次运行以下命令。

```shell
python -m pip install -r experiments/requirements.txt
python experiments/step-height/step_height.py
python experiments/vision/circle.py
python experiments/models/compare.py
python experiments/check.py
```

### 1. 先去掉台面倾斜，再算高度差

[生成点云](step-height/step_height.py) · [五项测试](step-height/test_step_height.py) · [为什么写入文件再读回会有差异](REVIEW.zh-CN.md)

示例以 0.02 mm 间距生成 192,921 个点，加入已知斜率、标准差为 1 µm 的高斯噪声和 1% 离群点。在第一个台面拟合基准平面，迭代剔除大残差点，再比较各台面的垂直残差中位数。

| 模拟参考高度 | 计算高度 | 有符号误差 |
| ---: | ---: | ---: |
| 50 µm | 50.003 µm | +0.003 µm |
| 80 µm | 79.998 µm | −0.002 µm |
| 110 µm | 109.998 µm | −0.002 µm |

脚本在当前目录生成 `steps.pcd`，已有同名文件时会保留原件。XYZ 为小端 float32，单位 mm。四块选区仅适用于这组模拟台阶。表中结果只反映固定随机种子的模拟实验，现场精度仍需参考件和重复采集来验证。

### 2. 从像素边缘算到实际坐标

[圆心与标定](vision/circle.py) · [四项测试](vision/test_circle.py)

先找到亮圆，沿 360 条射线取样，在灰度 128 的过渡处插值，再拟合圆心。默认合成图参考圆心为 (141.35, 112.70) px，拟合值为 (141.3498, 112.6963) px，中心偏差约 **0.0037 px**。用四组模拟配对点换算后，坐标为 (3.41350, 3.87304) mm。测试也检查了边缘截断、空白图和退化标定输入。

### 3. 看看模型比简单基线好多少

[模型对照](models/compare.py) · [测试](models/test_compare.py)

预先留出 25% 的测试数据。其余数据用于五折交叉验证，每折仅用训练部分拟合标准化参数，调整逻辑回归或岭回归的正则化强度。分类基线始终猜训练集中最常见的类别，回归基线始终预测训练集的中位数。

| 数据集 | 指标 | 基线测试值 | 训练集交叉验证 | 留出测试集 |
| --- | --- | ---: | ---: | ---: |
| Iris | 宏 F1 ↑ | 0.1600 | 0.9632 | 0.9230 |
| Wine | 宏 F1 ↑ | 0.1905 | 0.9854 | 1.0000 |
| Breast cancer | 宏 F1 ↑ | 0.3863 | 0.9745 | 0.9774 |
| Diabetes | 平均绝对误差 ↓ | 63.9550 | 45.5676 | 41.5073 |

上表使用随机种子 42 的一次划分。Wine 的测试集只有 45 条，这次全对也不能保证新数据上的表现。数据集仅供教学使用。
