### 翻牌小游戏
* 启动方式：终端cd至包的父级目录下，运行 python -m flip_card_game.main
* 游戏流程：
1. 主菜单 → Start Game / Leaderboard
2. 游戏中 → 3×6 共 18 张卡牌，点击翻牌找配对，不匹配 0.9s 后自动翻回；顶栏实时显示计时和配对进度
3. 通关 → 输入姓名保存成绩，或直接再来一局
4. 排行榜 → 按用时排序，前 3 名金/银/铜高亮，数据持久化到 flip_card_leaderboard.json
