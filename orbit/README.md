# 星轨 · 标志无限循环动画

小星沿倾斜椭圆轨道匀速环绕大星一周，6 秒一个周期，首尾完全重合，可无限循环。

## 文件

| 文件 | 说明 |
| --- | --- |
| `logo-orbit.svg` | 矢量动画（SMIL），浏览器直接打开即播放，颜色跟随 `currentColor` |
| `logo-orbit.gif` | 720 × 720 · 25 fps · 6 s · 无限循环 |
| `logo-orbit.mp4` | 1080 × 1080 · 30 fps · 6 s · H.264 |
| `poster.png` | 2160 × 2160 首帧静图 |
| `index.html` | 展示页（白底 / 深色底对照 + 下载） |

## 制作说明

- 大星与小星的轮廓由原图矢量化得到（9× 四角星，尖角保留）。
- 轨道取倾斜椭圆，主轴 −36°，长半轴 468 / 短半轴 344（原图坐标），保证小星全程不与大星相交（最小间距约 22 单位）。
- 小星绕行时带 ±6° 倾侧与 ±3% 呼吸，避免匀速自转的机械感。
- 循环点不存在跳变：轨道静止，只有小星在走。

## 重新生成

```bash
PY=/Users/huang/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3
$PY build/final_svg.py                 # 生成 logo-orbit.svg
# 用 build/capture.js（Chrome DevTools Protocol）逐帧截图，再用 ffmpeg 合成
```
