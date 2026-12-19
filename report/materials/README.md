# Project 4 实验报告草稿

本目录对应当前 P4：`D:\Kang\Documents\Python\Final\Project4-Multimodel-Retrieval`。本次核对的代码版本为 `eac54d3`，图像编码器复用记录为 `fbd573c`。本报告依据本机现有文件和本轮实测输出制作。

## 文件

以下路径均以 `report/` 为起点。

- `main.tex`：可编辑报告，五节英文标题、中文正文、课程模板封面及评阅页。第 1 张流程图直接用 TikZ 绘制。
- `figures/retrieval.pdf`：由当前 P4 编码器输出的十候选分数生成的矢量双向柱状图。
- `main.pdf`：本地编译预览。
- `materials/run-log.txt`：本次 `test.py --check` 及 README 两种查询的原始输出与退出码。
- `materials/retrieval-scores.json`：对应查询的 20 个原始分数、行号、第一/第二名及元数据。
- `materials/plot_retrieval.py`：重算分数并重绘检索图的脚本。只写报告目录中的图和数据。

## 本地编译

从 `report/` 打开 PowerShell。安装了完整 TeX Live 或 MiKTeX 时，运行两次 XeLaTeX，确保交叉引用更新。

```powershell
xelatex -interaction=nonstopmode -output-directory=materials/latex-build main.tex
xelatex -interaction=nonstopmode -output-directory=materials/latex-build main.tex
Copy-Item materials/latex-build/main.pdf main.pdf -Force
```

本机另外有独立的 XeTeX 编译驱动 Tectonic，可运行：

```powershell
tectonic --keep-logs --keep-intermediates --outdir materials/latex-build main.tex
Copy-Item materials/latex-build/main.pdf main.pdf -Force
```

Tectonic 在未缓存宏包或字体时可能需要获取 TeX 依赖。优先使用模板指定的 `Noto Serif CJK SC` 字体，缺少该字体时自动使用 `FandolSong`，分页可能随字体变化。正文使用 `xeCJK`、TikZ、amsmath、booktabs 等通用宏包。编译时保持 `figures/retrieval.pdf` 的相对位置。

本次使用 Tectonic 和模板指定的 Noto Serif CJK SC 字体在本地生成 5 页 PDF（封面、3 页正文、评阅页），逐页渲染并核对标题、公式、图表和交叉引用。字体通过临时 Fontconfig 配置加载。`materials/latex-build/` 为本地编译目录。报告中 Overleaf 编译及上传部分依据本人提供的项目经历撰写。

## Overleaf

将 `main.tex` 和 `figures/` 复制至自己的项目，保留目录结构。在 Overleaf Menu 中设置 Compiler 为 **XeLaTeX**、Main document 为 `main.tex`，点击 Recompile。附属日志、JSON 和 Python 脚本不参与 LaTeX 编译。

## 复现数值与绘图

在 P4 根目录使用已有 `cv` 环境。实际 Python 可执行文件位于 `C:\Users\Kang\miniconda3\envs\cv\python.exe`。环境中已经安装 Python 3.13.18、NumPy 2.5.4、Pillow 13.0.0、Matplotlib 3.11.2。依项目依赖要求，可在自己的实验环境中安装 `requirements.txt`；绘图另需 Matplotlib。

```powershell
$env:OPENBLAS_NUM_THREADS='4'
$env:OMP_NUM_THREADS='4'
python -B test.py --check
python -B test.py --text "a person riding a bicycle"
python -B test.py --image "demo_data/images/n24_017ea726-ccc3-5ace-840d-11dac408bbea.jpg"
python -B report/materials/plot_retrieval.py
```

绘图查询为 `a panda` 和 `cases.json` 中第 8 行（零基下标 7）的熊猫图片，横坐标为 1--10 的本地候选行号。重绘后应同时检查正文和图注的数值是否需要更新。

## 封面和版本对照

封面采用 Project 2 定稿 PDF 中的课程、学院、专业、姓名、学号和指导教师。实验日期为 2026.11.26 至 2026.12.20，提交日期为 2026.12.20。

- materials/version-comparison.pdf 并排展示旧版与本次更新封面的模板版，页码从封面起算。
- materials/previous-six-pages.pdf 是六页旧稿。旧稿中的代码版本信息和待填内容仅供对照。
- materials/before-cover-update.zip 保存本次填写封面前的五页稿及其源码。

## 参考材料与采用方式

- P4 的 `README.md`、`test.py`、三个模型文件、`demo_data/cases.json` 与 `demo_data/README.md`。执行结果来自本轮 P4，未将发放包 `CHECKS.json` 的旧检查结果当作实测。
- `D:\Kang\Documents\Python\Numpy\Numpy project\project1-numpy-student` 的当前图像编码器与共用文件进行 SHA-256 比较，三组均与 P4 对应文件一致；其中复用编码器的行为有 P4 Git 记录支持。P1 原报告 `Numpy\overleaf\Project1-Report-LaTeX\main-revised.tex` 参考实施及验证组织。
- `D:\Kang\Documents\Python\Matplotlib\Matplotlib project\pdf\Experiment_Report_Project2_Overleaf\main.tex`（P2 原报告）及项目绘图代码，参考并列比较、统一坐标及图注，数据来自当前 P4。
- `D:\Kang\Documents\Python\Experiment-Report-Template-SZU-main.zip`（课程通用实验报告模板）。按 Project 2 定稿和本次日期填写封面，保留原五节标题、Spot 1 至 3、Part 1 至 3 和完整评阅页。
