# 人物图片抓取脚本

该项目提供一个使用 Bing 图片搜索抓取人物照片的简易脚本。脚本会读取 `names.jsonl` 中的姓名，通过搜索结果提取原图链接并保存在 `images/` 目录中，方便快速收集演示或测试所需的头像素材。

## 功能特点
- 读取 JSONL 文件逐条获取姓名，控制台实时输出进度
- 自动创建 `images/` 目录并按 “姓名_序号.jpg” 命名图片
- 为防止文件系统冲突会清理非法字符
- 使用 `requests` 与 `BeautifulSoup` 模拟普通浏览器访问 Bing 图片页
- 加入 `time.sleep` 节流，降低触发反爬的风险

## 环境要求
- Python 3.10+
- 依赖：`requests`、`beautifulsoup4`

建议使用虚拟环境管理依赖：
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt  # 如未提供，可手动安装所需库
```

## 使用方法
1. 在项目根目录准备 `names.jsonl`，每行一个 JSON，如：
   ```json
   {"name": "特朗普"}
   {"name": "拜登"}
   ```
2. 运行脚本：
   ```bash
   python3 crawler.py
   ```
3. 程序会依次搜索姓名相关的人物照片，并将前 3 张图片保存到 `images/`。

## 注意事项
- Bing 页面结构若调整，`fetch_image_urls` 里的选择器可能需要同步更新。
- 若需更多图片，可在 `search_and_download` 中调高 `max_images` 参数，但请注意请求频率。
- 该脚本仅用于学习与演示，使用前请确认符合相关网站的使用条款以及当地法律法规。
