# Step 06 / Section Classification GPT Pro 任务包

文献数：274
章节数：7
单次上传任务ID：STEP06_FULL_20260422_131433
备用批次数：6

## 推荐方式：单次上传、单次下载

1. 在 ChatGPT Pro / GPT Pro 中新建一个对话。
2. 只上传一个文件：`upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md`。
   - 如果你的 GPT Pro 环境更适合 zip，也可以上传：`upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.zip`。
3. 点击 GUI 中“复制 GPT Pro 操作说明”，把复制出的提示词发送给 GPT Pro。
4. GPT Pro 应生成一个下载文件：`STEP06_FULL_RESULT.csv`。
5. 将下载的 `STEP06_FULL_RESULT.csv` 放入：`outputs/`。
6. 回到 ReviewFlow，执行“合并 AI 输出”和“校验合并表”。

## 备用方式：分批上传

如果 GPT Pro 提示文件过大、输出中断或无法一次生成 CSV，再使用 `batches/batch_001_prompt.md` 等分批处理。

## 边界

GPT Pro 负责：章节分类判断、间接章节判断、核心贡献提炼。
本地程序负责：任务包生成、输出合并、格式校验、Zotero 写回计划。
Zotero 插件负责：在本地 Zotero 7 写入标签与笔记。
