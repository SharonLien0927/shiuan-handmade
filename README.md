# 織日 Knit Days 網站說明

## 換成自己的「捲動播放」影片（連續圖片）

1. 拍一段 5–10 秒的影片：固定機位（腳架），拍作品從線團到完成的變化，或繞著作品慢慢轉一圈。
2. 安裝 ffmpeg（https://ffmpeg.org），把影片轉成連續圖片：

   ```powershell
   mkdir frames
   ffmpeg -i my-video.mp4 -vf "fps=20,scale=1600:-1" -q:v 4 frames/frame_%04d.jpg
   ```

   約 8 秒 × 20 張/秒 = 160 張，每張約 100–200KB。

3. 打開 `index.html`，找到最下面的 `SEQ` 設定，改成：

   ```js
   frames: { path:'frames/frame_', count:160, pad:4, ext:'.jpg' },
   ```

   `count` 填 frames 資料夾裡的圖片張數。

4. 在同一段設定的 `steps` 裡調整每張解說卡片：
   - `at`：卡片在第幾 % 出現（0 到 1）
   - `x`、`y`：白色圓點在畫面上的位置（%）
   - `side`：卡片在左邊還是右邊

用連續圖片會比直接播放影片順很多，這也是參考網站的做法。

## 換照片

所有照片目前都是 Unsplash 的示範圖（網址 `images.unsplash.com/...`）。
把 `src="..."` 換成自己的照片路徑即可，例如 `src="images/granny-square.jpg"`。

## 3D 毛線球

封面上的毛線球是用 three.js 即時算出來的 3D 模型，顏色可在 `palette=[...]` 修改。

## 新增作品

作品資料都在 `data/works.json`：
1. 照片放到 `images/works/`（建議長邊 1600px 以內）。
2. 在 `works` 清單裡複製一段 `{ ... }`，修改名稱、分類、照片路徑、介紹、價格。
3. `custom` 填 `true` 代表可以客製；`shopUrl` 填 7-11 賣貨便的商品連結（沒有就留 `""`，購買按鈕會呈現不能按）。
4. `featured` 填 `true` 會出現在首頁的精選作品。

## 新增文章

文章原稿在 `content/articles/`（Markdown 格式）：
1. 複製一篇 `.md`，修改最上方的設定（title、slug、category、date、order、read、summary、cards）。
2. IG 圖卡放到 `images/articles/<slug>/`，檔名 `card-01.jpg`、`card-02.jpg`…（第一張會當封面）。
3. 在專案資料夾執行下面指令，就會產生文章網頁、文章列表，並更新首頁的最新文章：

   ```powershell
   python tools/build_articles.py
   ```
