# P4：NumPy 图文编码与检索（学生版）

想直接体验文搜图和图搜文？请看 [Web 快速启动](#web-快速启动)，下载 [v1.0.0 的模型和 410 组图文](https://github.com/tmskang/Project4-Multimodel-Retrieval/releases/tag/v1.0.0)。

完成真实 OpenCLIP ViT-B-32 的图像编码、文本编码、相似度和目标函数练习。学生模型代码直接来自课程原学生版：保留 **TODO-01 至 TODO-09，共 45 处步骤空位**。只填写 `image_encoder.py`、`text_encoder.py`、`clip.py` 中标记的步骤；预处理、已有步骤、参数和参考数据保持原样。

| 练习 | 文件与方法 | 保留的步骤空位 | 内容 |
| --- | --- | ---: | --- |
| TODO-01 | `image_encoder.py` / `ImageEncoder.patchify` | 3 | Patch 分块与轴顺序 |
| TODO-02 | `image_encoder.py` / `MultiHeadAttention.split_heads` | 2 | 多头拆分 |
| TODO-03 | `image_encoder.py` / `MultiHeadAttention.__call__` | 11 | Q/K/V、注意力分数、系数与输出 |
| TODO-04 | `image_encoder.py` / `TransformerBlock.__call__` | 8 | Norm、MLP 与两次残差 |
| TODO-05 | `image_encoder.py` / `ImageEncoder.embed` | 3 | Patch 投影、CLS 与位置 |
| TODO-06 | `image_encoder.py` / `ImageEncoder.__call__` | 7 | 图像编码与单位化 |
| TODO-07 | `text_encoder.py` / `TextEncoder.__call__` | 4 | 因果文本编码与 EOT 池化 |
| TODO-08 | `clip.py` / `CLIP.similarity` | 1 | 图文相似度 |
| TODO-09 | `clip.py` / `CLIP.contrastive_loss` | 6 | 对称 CLIP 目标函数 |

## 环境与运行

使用 Python 3.9 或更新版本；仅需 NumPy 和 Pillow。无需 GPU。先安装依赖，再在本 README 所在目录运行命令：

```bash
python -m pip install -r requirements.txt
python -B test.py --check
python -B test.py --text "a person riding a bicycle"
python -B test.py --image "demo_data/images/n24_017ea726-ccc3-5ace-840d-11dac408bbea.jpg"
python -B test.py --interactive
python -B test.py --text "a basketball player" --output results
```

直接运行 `python -B test.py` 会进入连续交互，输入 `q` 退出。文搜图返回最佳图片路径；图搜文返回最佳 caption 和 headline。学生版尚未完成时会以退出码 2 提示首个缺失步骤；填完后再运行完整检查。可以从其他目录用脚本的相对路径启动，模型和演示数据会按脚本位置查找；查询图片及 `--output` 路径按当前工作目录解释。

## 复用已完成的 P1 图像编码器

如果已经完成并通过 P1 检查，可将**自己完成的 P1 `image_encoder.py`** 与 P1 给定的 **`helpers.py`** 一起复制到本目录，覆盖对应文件。两版 P4 都已附带同一份给定 `helpers.py`，它是 P1 的数值辅助代码，供复用时直接导入。

`ImageEncoder(weights)`、`LayerNorm`、`TransformerBlock(weights, prefix, heads)` 及 `causal` 开关保持兼容。覆盖后继续使用本包完整的 `openclip.npz`，并运行 `python -B test.py --check`；P1 的仅图像参数文件不能替换它。保留本包 `text_encoder.py`、`clip.py` 和预处理/检查入口，继续完成 TODO-07 至 TODO-09。基础学生包仍保留原九组、45 处空位；复用自己已完成的 P1 是另一条完成图像部分的路径。

## 模型与文件

图像输入为 `[B,3,224,224]`，文本输入为 `[B,77]`；图像和文本各输出归一化的 `[B,512]`。使用现有完整微调权重，图像塔 12 层、宽度 768、12 个头；文本塔 12 层、宽度 512、8 个头。保留原有英文 Step 注释及尺寸约定，使用基础 NumPy 与 Python 完成题目。

- 六个原始 Python 模块：图像/文本预处理、图像/文本编码、CLIP 运算、检索与检查入口；另附给定 `helpers.py`，供复用完成的 P1 图像编码器。
- `openclip.npz`：原有完整图像与文本参数及 BPE merges，两版相同。不要用 P1 的仅图像权重替代。
- `requirements.txt`：NumPy、Pillow；其余依赖来自 Python 标准库。
- 根目录 `data.csv`：原始 20,000 条记录，字节不变；用于保留完整数据来源。
- `demo_data/data.csv`：按既有十条案例顺序抽取的完整源记录，包含原始文本、网址与图片 SHA-256。
- `demo_data/images/`、`cases.json`、`reference.npz`：完整的十案例本地运行材料，参考来自已有教师 FP32 文件。
- `SOURCE-MANIFEST.json`：每个文件的来源、SHA-256、复制/链接动作与有意改动。

本便携发放包只附十条演示的图片与运行材料；`test.py` 的外部 `--full-gallery` 模式已移除。根 CSV 保留 20,000 条原始记录，并不表示随包附带全部图片或全量候选特征。训练工程及大数据训练材料未附带；这里保留原推理与目标函数练习。

运行、检查均使用本地文件，无需联网。十个精选案例用于代码核对，不代表完整数据集准确率。请保留整个目录结构，并将 `openclip.npz` 与六个原始模块及 `helpers.py` 置于同一目录；`demo_data/` 不可拆走。数据恢复说明见 [demo_data/README.md](demo_data/README.md)。

## 完成与提交

依据每个空位旁的 Step 说明实现计算，并运行独立参考与十案例检查。记录运行方法、检查结果、主要维度变化及调试过程；保留原九组练习。评分、报告、展示及截止时间以课程已发布要求为准。

学生包不包含完整实现或逐步答案。

## Web 快速启动

网页使用 Project 4 的 NumPy OpenCLIP 模型和 Matplotlib。以下步骤适用于全新安装，已用 Python 3.12 验证。

1. 下载 [v1.0.0 源码](https://github.com/tmskang/Project4-Multimodel-Retrieval/archive/refs/tags/v1.0.0.zip) 并解压，或者运行 `git clone --branch v1.0.0 https://github.com/tmskang/Project4-Multimodel-Retrieval.git`。
2. 下载 [model.zip](https://github.com/tmskang/Project4-Multimodel-Retrieval/releases/download/v1.0.0/model.zip) 和 [gallery-410.zip](https://github.com/tmskang/Project4-Multimodel-Retrieval/releases/download/v1.0.0/gallery-410.zip)，将两个 ZIP 放在本 README 所在目录。已有个人图库的用户请先备份 `Web/gallery/`，解压会覆盖图库清单和特征缓存。
3. 在该目录打开终端，执行以下命令。已有同一份课程权重 `openclip.npz` 时可跳过模型包的下载和解压。

```bash
python -m zipfile -e model.zip .
python -m zipfile -e gallery-410.zip .
python -m pip install -r Web/requirements.txt
python Web/app.py
```

浏览器打开 [本地检索页](http://127.0.0.1:8000)，输入 `a panda` 试搜，或进入“我的图库”查看 410 条记录。停止时在该终端按 Ctrl+C。

如果 8000 端口已被占用，改用 8001：

```bash
python -c "import uvicorn; from Web.app import app; uvicorn.run(app, host='127.0.0.1', port=8001)"
```

然后打开 http://127.0.0.1:8001 。

页面支持文搜图和图搜文，并显示相似度柱状图。也可以在“我的图库”里添加新的图文。

### 直接使用预计算特征

初始图库有 410 组图文：课程自带的 10 组演示样例，加上从本项目根目录 `data.csv` 所记录的 N24News 图文数据中按主题抽取并下载的 400 组。`data.csv` 共 20,000 条纽约时报 / N24News 记录，含标题、图片说明和图片网址。

解压后，项目根目录应有 `openclip.npz`。图库包保留了原有目录结构，包含 `demo_data/images/` 下的 10 张图片、`Web/gallery/images/` 下的 400 张图片、`Web/gallery/records.json` 和 `Web/gallery/features.npz`。直接启动 Web 只需要这两个资源包和源码。

首次启动会校验图片、按顺序排列的图文记录、模型权重和编码相关源码的内容。文件时间、所在目录以及 Python 源码的 LF/CRLF 换行差异不影响复用。匹配时直接读取两组预计算的 512 维向量。缓存缺失、旧版校验标识或内容不匹配时，程序会根据当前图库重新编码。

### 可选：从课程数据重新构建图库

仅在需要重新抽样时运行下方脚本。它会替换当前清单和特征缓存，原有的个人图文条目也会从清单中移除。请先停止 Web 服务并备份个人图库。

重建需要课程包中的 `data.csv`、`demo_data/cases.json`、`demo_data/images/` 和 `openclip.npz`，以及可访问原始图片网址的网络环境。课程的 `test.py --check` 还需课程包中的 `demo_data/reference.npz`。

```bash
python -B Web/build_gallery.py
```

脚本保留 10 组演示样例，按各主题在 CSV 中的比例分配 400 个名额，复用已下载图片并补充下载，再重建记录和特征。网址可用性和并发下载完成顺序会影响入选图片及排列顺序。需要复现本次发布的 410 组图文时，直接使用上方图库包。
