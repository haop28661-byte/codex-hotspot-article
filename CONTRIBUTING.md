# Contributing

感谢你愿意改进 Hotspot Article。

## 提交前检查

请确保改动没有削弱以下底线：

- 文章中的关键事实能够追溯真实来源。
- 事实、当事方说法、媒体判断和作者推断保持区分。
- 图片下载验证不被描述为版权许可。
- 完整交付仍要求 5–10 张已验证图片，失败时如实降级为部分完成。
- 长文、短版和配图清单继续满足确定性验收规则。
- 不在仓库中加入真实文章、用户目录、凭据、临时下载或缓存文件。

## 开发流程

1. 从 `main` 创建分支。
2. 修改内容并补充或更新测试。
3. 在仓库根目录运行：

   ```bash
   uv run --python 3.12 --with-requirements requirements.txt python -m unittest discover -s scripts -p "test_*.py"
   ```

4. 检查 `git diff`，确认没有无关文件或敏感路径。
5. 提交 Pull Request，说明改动解决了什么问题，以及如何验证。

## 文档改动

README 和参考文档应使用清楚、可执行的句子。新增示例时，不要依赖某台电脑特有的固定盘符；需要展示路径时使用 `<delivery-root>`、`<skill-root>` 或通用占位符。

## 许可证

提交代码即表示你同意以本项目的 [MIT License](LICENSE) 授权你的贡献。
