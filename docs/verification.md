# 复现交付验收

在仓库根目录运行。Python 3.10 及以上可用。图像检查需要 requirements.txt 中的 Pillow。没有 uv 时可以在独立虚拟环境中运行 `python -m pip install -r requirements.txt`，再直接运行下列 Python 命令。

## 一次完整验收

```sh
uv run --python 3.12 --with-requirements requirements.txt python scripts/validate_deliverable.py examples/apollo11 --status complete --language zh-CN --audit-dir evals/apollo
```

成功时会打印 PASS complete。这个历史样例只有 NASA 一组来源，核对表中的使用边界另见图片清单，脚本会提示复核。示例中的事实记录只演示部分内容。每篇新稿都要重新研究并覆盖全部重要主张。

新任务把以下记录放在每个语种独有的临时目录，与 staging 同级。最终交付文件夹不能含有这些记录。

| 文件 | 生成与复核 |
|---|---|
| [plan.json](../evals/apollo/plan.json) | 保存用户确认的 plan.py 输出。多语言任务传入当前 --language。 |
| [evidence.json](../evals/apollo/evidence.json) | 按[研究协议](../references/research-protocol.md)登记原始出处、独立来源组、原文定位和两版确切短句。 |
| [review.json](../evals/apollo/review.json) | 按[写作标准](../references/story-first-writing.md)记录选题、反证、修改和复查。用 scripts/editorial.py 生成文本指纹。 |
| [visual.json](../evals/apollo/visual.json) | 用 scripts/image_checks.py 生成空表，再逐图填写观察和来源比对结果。 |

临时目录和最终目录各验一次。同一组记录必须同时通过。图片或文稿改动后，先复核受影响的段落、授权和来源，再更新指纹。脚本无法判断材料是否真实、页面是否独立，或图片中的人是谁。

历史交付仍可省略 --audit-dir，执行基础检查。指定 --images 8 可单独核对数量。部分完成和继续配图见[交付说明](../references/delivery-and-reporting.md)。没有解码器时保留文字，按部分完成验收。不要让未验证的图片进入成品。

## 回归测试

```sh
python -m unittest discover -s scripts
python evals/replay.py --check
python evals/stress.py
```

replay 在临时副本上每次只改一个条件。用 --root 指向旧版仓库可重跑基线，旧版不支持的固定图片数量按未拦截计。stress 使用同一时长的两个文本位置、五张原图进行重复变异，测试覆盖不能换算为生产错误率。测试期间不改动样稿。

## 写作盲评

```sh
python evals/blind.py trial --pair examples/apollo11/终稿.md evals/reading-candidate.md --readers 3
python evals/blind.py trial
```

先运行第一条。只给每位评审自己的 reader 子目录，保管好 key.json。清晰度、自然度、叙事、准确性分别填 A、B 或 tie。收齐后再运行第二条。用同一组冻结资料核对事实。任何准确性退步都要单独调查。新选题和真人评测应使用独立样本。

## 耗时

`python evals/benchmark.py <旧版脚本目录> --legacy` 交替执行五次新旧校验，包含进程启动。比较两个都支持完整私有记录的版本时去掉 --legacy。对每篇生产任务需要单独测量时，用 scripts/run_metrics.py 在工作区按阶段记录时间。一个文件只给一个语种的一个写入者。未提供的调用数、Token 和费用表示未知。保留必要的汇总数据，按原有规则清理临时工作区。
