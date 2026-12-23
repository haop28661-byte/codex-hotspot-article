# Article editions

This skill can create separate editions in Simplified Chinese, Traditional Chinese, English, Japanese and Korean. Conversation language and article language are independent.

Say `用中文交流，生成英文文章` or `Speak English and write a Japanese edition`. Say `仅这次` for a one-off choice. Platform and style also persist on request. Project defaults can be saved with `scripts/plan.py --save`. A new topic always gets a fresh plan. The default is to show the plan and wait for confirmation.

English long-form ranges use words. Chinese, Japanese and Korean ranges use visible characters. The compact edition stays within 900 visible characters. Each edition keeps its own sources, fact ledger, reviews and rights notes.

Styles are `auto`, `analysis`, `story`, `commentary`, `explainer`, `news` and `social`. Platforms are `x`, `wechat`, `xiaohongshu`, `zhihu`, `medium` and `markdown`. These adjust presentation and do not weaken research or validation.
