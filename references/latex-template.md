# 专题卷 LaTeX 模板与交付规范

## 1. 统一模板（题目 / 答案共用）

```latex
\documentclass[11pt]{article}
\usepackage[fontset=windows]{ctex}   % Windows 上必须显式 fontset，否则中文不显示
\usepackage[a4paper,top=2.3cm,bottom=2.0cm,left=2.0cm,right=2.0cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{xcolor}
\usepackage{fancyhdr}
\definecolor{rulegray}{gray}{0.55}
\definecolor{deepblue}{RGB}{20,60,110}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small\color{rulegray} <课程名>\quad 期末专题训练}
\fancyhead[R]{\small\color{rulegray} 专题N\quad <考点名>}
\fancyfoot[C]{\small\thepage}
\renewcommand{\headrulewidth}{0.3pt}
\setlength{\parindent}{0pt}

% 纯文字题
\newcommand{\qtext}[2]{%
\noindent\begin{minipage}{\linewidth}%
{\heiti\small\color{deepblue} #1}\par\vspace{3pt}%
#2%
\end{minipage}\par\vspace{10pt}}

% 文字题干 + 单独图（推荐形态）
\newcommand{\qblk}[4]{%
\noindent\begin{minipage}{\linewidth}%
{\heiti\small\color{deepblue} #1}\par\vspace{3pt}%
#2\par\vspace{4pt}%
{\centering\includegraphics[width=#3\linewidth]{#4}\par}%
\end{minipage}\par\vspace{10pt}}

% 题干与图同宽同题（不推荐，仅在题干为图时使用）
\newcommand{\qimg}[3]{%
\noindent\begin{minipage}{\linewidth}%
{\heiti\small\color{deepblue} #1}\par\vspace{2pt}%
\includegraphics[width=#2\linewidth]{#3}%
\end{minipage}\par\vspace{12pt}}

% 题干 + 题干 + 图（一次性成组，便于与旧稿并存）
\newcommand{\qt}[4]{%
\noindent\begin{minipage}{\linewidth}%
{\heiti\small\color{deepblue} #1}\par\vspace{3pt}%
#2\par\vspace{4pt}%
{\centering\includegraphics[width=#3\linewidth]{#4}\par}%
\end{minipage}\par\vspace{10pt}}

\newcommand{\blank}{\underline{\hspace{2.4cm}}}   % 填空位

\begin{document}
\begin{center}
{\zihao{2}\heiti 专题N\quad <考点名>}\\[6pt]
{\zihao{5}\color{rulegray} 题目}    % 答案文件写 参考答案
\end{center}
\vspace{2pt}
{\color{rulegray}\rule{\linewidth}{0.6pt}}
\vspace{8pt}

... 条目 ...

\end{document}
```

答案文件把 `\qtext/\qblk/\qimg` 换成 `\aitem{标签}{文字}`、`\aimg{标签}{图宽}{图}`（`\aimg` 第一个参数是宽度，检查脚本要跳过）。

## 2. 条目规范

- 标签统一为 `序号.\ 年份卷别\ \ \ 大题、小题`（如 `3.\ 2020A\ \ 二`）；去重合并的条目写 `4.\ 2020B\ \ 一、1；2024B\ \ 一、1`，**分数只挂在实际题号后面**，不要挂到被删来源上。
- 图宽取 `0.5~0.9\linewidth`：按图形宽高比挑，横长图 0.75–0.9，接近方形 0.5–0.6，窄高图 0.35–0.5。
- 题目文件不放答案、不放“解：”；答案文件不放题面。

## 3. 编译与交付

```powershell
# 必须在 tex 目录内编译，不要用 -output-directory（相对图路径会失效）
Push-Location <work>\tex
& "E:\texlive\2026\bin\windows\xelatex.exe" -interaction=nonstopmode topicN_q.tex
& "E:\texlive\2026\bin\windows\xelatex.exe" -interaction=nonstopmode topicN_a.tex
Pop-Location
```

- 单份 10–20 s；`Output written on ... (N pages).` 即成功，`! ` 才是错误。
- 交付文件名：`专题N_<考点名>_题目.pdf` / `专题N_<考点名>_答案.pdf`，与内容里的标题完全一致；覆盖前先确认没有旧版本残留。
- `Copy-Item -Force` 报 “being used by another process” 说明用户正打开该 PDF，等一下重试，不要改名规避。
