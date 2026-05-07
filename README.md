# vidget 视频下载工具使用文档

支持 YouTube（含 Shorts）和抖音视频下载，输出 H.264 MP4，兼容所有播放器。

---

## 安装

```bash
cd ~/vidget
pip install -e .
```

依赖：
- Python 3.10+
- ffmpeg（`brew install ffmpeg`）
- IINA 或 VLC（推荐播放器，支持 .srt 字幕）

---

## YouTube 下载

### 基本用法

```bash
# 下载视频（H.264，最佳画质）
vidget https://www.youtube.com/watch?v=96jN2OCOfLs

# 下载到指定目录
vidget https://www.youtube.com/watch?v=96jN2OCOfLs -o ~/Downloads
```

### 下载字幕

YouTube 视频通常有自动生成字幕，可指定语言：

```bash
# 下载中文字幕
vidget <URL> --subs --lang zh-Hans

# 同时下载英文和中文字幕（使用 yt-dlp 直接调用）
.venv/bin/python -m yt_dlp \
  --cookies-from-browser chrome \
  --js-runtimes node \
  --remote-components ejs:github \
  -f "bestvideo[vcodec^=avc1]+bestaudio/bestvideo+bestaudio/best" \
  --merge-output-format mp4 \
  --write-auto-sub \
  --sub-langs "en,zh-Hans" \
  --sub-format srt \
  -o "/Users/shmiyujun/%(title)s.%(ext)s" \
  <URL>
```

字幕文件（`.srt`）与视频保存在同一目录，IINA 播放时自动加载。

### 提取音频

```bash
vidget <URL> --audio
# 输出为 .mp3，192kbps
```

### 批量下载

```bash
# 新建 urls.txt，每行一个 URL，# 开头为注释
vidget --batch urls.txt -o ~/Downloads
```

### 注意事项

- YouTube 需要 Chrome 浏览器登录状态，工具自动读取 Chrome Cookie
- 首次下载时会从 GitHub 拉取 JS solver，需要网络畅通
- 如遇 bot 检测报错，请确保 Chrome 中已登录 YouTube 账号

---

## 抖音下载

抖音有反爬机制，需要用 Playwright 控制 Chrome 浏览器拦截视频流。

### 获取视频链接

在抖音 App 中：「分享」→「复制链接」，得到类似 `https://v.douyin.com/xxxxxx/` 的短链接。

### 下载脚本

将以下脚本保存为 `/tmp/douyin_dl.py`，修改 `VIDEO_ID` 后运行：

```bash
cd ~/vidget
.venv/bin/python /tmp/douyin_dl.py
```

**脚本内容（`/tmp/douyin_dl.py`）：**

```python
import asyncio, re, sys, subprocess
from pathlib import Path
from playwright.async_api import async_playwright

VIDEO_ID = "填入视频ID"   # 从短链重定向后的 URL 中提取
OUTPUT_DIR = Path("/Users/shmiyujun")

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            args=["--disable-blink-features=AutomationControlled", "--no-first-run"]
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )
        import yt_dlp.cookies as c
        jar = c.extract_cookies_from_browser('chrome')
        pw_cookies = [
            {"name": ck.name, "value": ck.value,
             "domain": ck.domain if ck.domain.startswith('.') else '.' + ck.domain,
             "path": ck.path or "/", "secure": bool(ck.secure)}
            for ck in jar if 'douyin' in ck.domain or 'bytedance' in ck.domain
        ]
        await context.add_cookies(pw_cookies)

        page = await context.new_page()
        streams = {}

        async def intercept(response):
            url = response.url
            if not re.search(r'zjcdn\.com|douyinvod|video/tos|aweme.*play', url):
                return
            try:
                hdrs = response.headers
                cr = hdrs.get('content-range', '')
                m_cr = re.search(r'/(\d+)$', cr)
                size = int(m_cr.group(1)) if m_cr else int(hdrs.get('content-length', 0))
                if size < 100_000:
                    return
                is_audio = 'audio' in url or 'qs=0' in url
                kind = 'audio' if is_audio else 'video'
                if kind not in streams or size > streams[kind][0]:
                    streams[kind] = (size, url)
                    print(f"\n[+] {kind} {size/1024/1024:.1f}MB")
            except:
                pass

        page.on("response", intercept)

        try:
            await page.goto(f"https://www.douyin.com/video/{VIDEO_ID}",
                          wait_until="domcontentloaded", timeout=30000)
        except:
            pass

        await asyncio.sleep(3)
        try:
            await page.click("video", timeout=2000)
        except:
            pass

        for i in range(20):
            await asyncio.sleep(1)
            print(f"\r[*] {i+1}s  {list(streams.keys())}", end="", flush=True)
            if 'video' in streams and 'audio' in streams:
                await asyncio.sleep(2)
                break

        title = f"douyin_{VIDEO_ID}"
        try:
            og = await page.evaluate("document.querySelector('meta[property=\"og:title\"]')?.content")
            if og and '验证码' not in og:
                title = re.sub(r'[/\\:*?"<>|]', '_', og)[:80].strip()
        except:
            pass

        await browser.close()
        print(f"\n[*] {title}")

        if not streams:
            print("[-] 未捕获到视频流，请重试")
            sys.exit(1)

        out_path = OUTPUT_DIR / f"{title}.mp4"

        if 'video' in streams and 'audio' in streams:
            vurl, aurl = streams['video'][1], streams['audio'][1]
            subprocess.run([
                "ffmpeg", "-y",
                "-headers", "Referer: https://www.douyin.com/\r\n", "-i", vurl,
                "-headers", "Referer: https://www.douyin.com/\r\n", "-i", aurl,
                "-c:v", "libx264", "-crf", "22", "-preset", "fast",
                "-c:a", "aac", "-b:a", "128k", str(out_path)
            ])
        elif 'video' in streams:
            subprocess.run([
                "ffmpeg", "-y",
                "-headers", "Referer: https://www.douyin.com/\r\n",
                "-i", streams['video'][1],
                "-c:v", "libx264", "-crf", "22", "-preset", "fast", str(out_path)
            ])
        else:
            # 只拿到音频流时，音频流实际可能包含视频（抖音有时混流）
            subprocess.run([
                "ffmpeg", "-y",
                "-headers", "Referer: https://www.douyin.com/\r\n",
                "-i", streams['audio'][1], "-c", "copy", str(out_path)
            ])

        print(f"[+] 已保存：{out_path} ({out_path.stat().st_size/1024/1024:.1f}MB)")

asyncio.run(main())
```

### 获取视频 ID

短链会自动重定向，视频 ID 在重定向后的 URL 中：

```bash
curl -sI "https://v.douyin.com/xxxxxx/" | grep location
# 输出示例：location: https://www.douyin.com/video/7635710290893573411
#                                                    ^^^^^^^^^^^^^^^^^^^
#                                                    这就是 VIDEO_ID
```

### 注意事项

- 需要 Chrome 浏览器保持运行，且已登录抖音账号
- 下载时会短暂弹出一个 Chrome 窗口（自动关闭）
- 如遇验证码页面，说明 Cookie 已过期，重新在 Chrome 中打开抖音页面后再试
- 抖音视频分视频流和音频流分开传输，脚本会自动合并为 H.264 MP4

---

## 播放字幕

推荐使用 **IINA**（`brew install --cask iina`）：

- 将 `.mp4` 文件拖入 IINA，自动加载同目录同名 `.srt` 字幕
- 菜单 → Subtitles 可切换字幕语言
- QuickTime 不支持 `.srt` 字幕

---

## 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| YouTube 报 bot 检测 | Cookie 未传递 | 确保 Chrome 已登录 YouTube |
| 视频无法播放 | VP9/HEVC 编码 | 已默认优先 H.264，重新下载 |
| 抖音只有音频 | 视频流未被拦截 | 重新运行脚本，等待更长时间 |
| 抖音遇验证码 | Cookie 失效 | 在 Chrome 中打开抖音刷新登录态后重试 |
| 字幕不显示 | QuickTime 不支持 | 改用 IINA |
