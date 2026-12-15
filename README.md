# Tree Crown LOD · 树木网格生成器

给同一个树种和随机种子，生成适合不同观察距离的松树或阔叶树。五档细节级别（LOD）从近处可辨的枝杈和叶片到远处的 24 个三角面。只需要 Python 和 NumPy，导出的 PLY 可直接导入 Blender。

## 生成两棵树

在仓库根目录执行。验证环境为 Python 3.9.6、NumPy 2.0.2。

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 tree.py pine.ply --species pine --lod -1 --height 12 --seed 1113
python3 tree.py grove/oak.ply --species broadleaf --lod 1 --height 8 --seed 42
```

程序自动创建目标目录，若输出文件已存在则停止。默认参数为松树、LOD 1、地上高度 8 米、种子 0。根部位于原点附近，向下延伸一段树干，便于在坡面种植。

PLY 使用 ASCII 格式，Z 轴向上，1 单位为 1 米。每个顶点带有 8 位 sRGB 颜色。若导入 Blender 后只看到灰色模型，可在实体着色的颜色选项中选择属性，或在材质里将网格的颜色属性接到基础色。

## 按观察距离选择细节

| LOD | 松树三角面 | 阔叶树三角面 |
| --- | ---: | ---: |
| -1 | 7,982 | 8,130 |
| 0 | 1,008 | 1,008 |
| 1 | 244 | 244 |
| 2 | 62 | 62 |
| 3 | 24 | 24 |

不同级别会重建枝条和树冠，顶点之间没有逐点对应关系。程序按指定级别导出单个模型，距离切换由使用场景控制。这里的松树和阔叶树是两类艺术化树形，细枝与叶片也没有封闭成可直接打印的实体。

## 直接取得数组

```python
from botany import crown_arrays

xyz, faces, rgb = crown_arrays("broadleaf", lod=0, seed=42)
xyz *= 8.0
```

`botany.py` 保留《澄江晓行》中的原始生成算法。顶点位置和线性 RGB 为 float32，三角面索引为 int32，从 0 开始。最高点默认归一化到 Z = 1，上例将树高调至 8 米。

运行 `python3 -B -m unittest -v` 检查两个树种的全部细节级别、顶点色、索引范围、相同种子的复现与文件覆盖保护。
