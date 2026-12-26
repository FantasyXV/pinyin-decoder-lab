# 拼音解碼實驗室

[先聽「我要買票」](https://fantasyxv.github.io/zh/projects/chinese-pronunciation-master/?phrase=ticket#demo) · [English](README.md) · [計分方式與資料來源](docs/method.md)

**「我要買票」，怎麼變成了「我要賣掉」？**

初學者想說 `piao`，卻把它念成 `biao`。語音家教如果只留下修正後的文字，就看不出哪個音需要重練。我為專題訓練兩套辨識模型，一套逐個字母拼出讀音，另一套直接辨識完整音節。

在這段合成語音中，兩套模型的第一名都是 `biao`。正確的 `piao` 在字母模型排第二，在音節模型排第五。當候選只有這兩種讀法，語言模型會選 `piao`。放進所有有效的候選，第一名卻變成 `diao`。拼音沒有標聲調時，`wo yao mai diao` 也能讀成「我要賣掉」。

[![兩套模型各取第一名時找不到 piao。字母取前二、音節取第一時，piao 得到第一名。兩邊各取前二後，它降到第二名。加入完整候選後，它降到第三名。](docs/ticket.svg)](https://fantasyxv.github.io/zh/projects/chinese-pronunciation-master/?phrase=ticket&letters=2&syllables=1#decoder)

[先保留兩個字母候選和一個音節候選](https://fantasyxv.github.io/zh/projects/chinese-pronunciation-master/?phrase=ticket&letters=2&syllables=1#decoder)，再把音節候選加到 2 個，看看第一名變成什麼。[對照 Python 執行結果](https://fantasyxv.github.io/zh/code/#pinyin)。

## 自己動手試

下載程式碼後，在專案根目錄使用 Python 3.10 以上版本執行。只需要 Python 內建的標準函式庫，全程可離線操作。

```sh
python -m pinyin_lab rank ticket --letters 2 --syllables 1
python -m pinyin_lab rank ticket --letters 2 --syllables 2
python -m pinyin_lab rank ticket --trace
```

看輸出中 **Context winner** 的最後一個音節。三次依序是 `piao`、`gao`、`diao`。完整清單共有七條不重複、可計分的路徑。`piao` 的整句分數是 −37.564964，排第三，比 `biao` 的 −38.556790 高。這些數字是語言模型逐音節 log₂ 分數的總和。兩套語音辨識模型的原始排名另外列出。

## 關掉其中一套模型

```sh
python -m pinyin_lab rank mandarin --syllables 0
python -m pinyin_lab rank mandarin --letters 0
python -m pinyin_lab compare
```

[聽聽「中文」](https://fantasyxv.github.io/zh/projects/chinese-pronunciation-master/?phrase=mandarin#demo)。這次只有音節模型留下 `zhong`。字母模型的候選裡已經沒有這個讀法，再怎麼重新排序也找不回來。

| 合成語句 | 兩者首選 | 原意 | 字母排名 | 音節排名 | 完整清單的語境首選 |
| --- | --- | --- | ---: | ---: | --- |
| [我要買票](https://fantasyxv.github.io/zh/projects/chinese-pronunciation-master/?phrase=ticket#decoder) | biao | piao | 2 | 5 | diao |
| [我想學中文](https://fantasyxv.github.io/zh/projects/chinese-pronunciation-master/?phrase=mandarin#decoder) | zong | zhong | — | 2 | zhong |
| [我想吃飯](https://fantasyxv.github.io/zh/projects/chinese-pronunciation-master/?phrase=lunch#decoder) | fang | fan | — | 2 | fan |
| [我想看書](https://fantasyxv.github.io/zh/projects/chinese-pronunciation-master/?phrase=reading#decoder) | su | shu | 2 | 2 | shu |

表中只列出發生變化的音節，排名以完整句子為單位。橫線代表候選中沒有這條路徑。這四個特別挑選的例子適合討論錯誤原因，無法用來估計真人辨識準確率。

## 逐格看模型做了什麼

- [多出來的 g](https://fantasyxv.github.io/zh/projects/chinese-pronunciation-master/#repair) 出現在另一個合成聲音的第 33 格。先跑 `python -m pinyin_lab frames repair --through 33`，再用 `python -m pinyin_lab repair` 比較 `yao` 和 `yang` 這兩種只要改一個字母的修正。
- [剪短 piào 的送氣](https://fantasyxv.github.io/zh/projects/chinese-pronunciation-master/#aspiration)。跑 `python -m pinyin_lab air`。從剪去 64 毫秒增加到 72 毫秒，兩套模型都把 `piao` 改判為 `biao`。到了 80 毫秒，兩邊的結果開始分歧。
- `python -m pinyin_lab compare --csv` 列出四個例子共 140 種輸入組合。也能在 `rank` 指令加上 `--beam`，限制每一步保留幾種不同的拼音前綴。

## 我的工作

我在國立臺北大學擔任三人專題組長，負責訓練語音辨識模型和設計拼音解碼演算法。[中文語音大師](https://fantasyxv.github.io/zh/projects/chinese-pronunciation-master/) 團隊在日內瓦國際發明展獲得金牌。這個 Python 版本以公開的模型輸出重算候選排名，讓每一步都能檢查。這裡沒有參與者錄音、神經網路權重或訓練語料，也無法辨識新錄音。

執行 `python -m unittest -v`，可用完整枚舉核對每組結果，逐格檢查模型輸出，並觀察只保留一條路徑時，如何提早淘汰最後分數較高的句子。

[搜尋程式](pinyin_lab/search.py) · [候選資料](pinyin_lab/data/candidates.json) · [方法與限制](docs/method.md) · [個人網站](https://fantasyxv.github.io/zh/)
