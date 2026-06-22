"""游戏模型层 - 数据与逻辑"""

import random
import json
import os
import time as _time
from .defines import (
	GRID_ROWS, GRID_COLS, TOTAL_PAIRS, LEADERBOARD_FILE
)


class Card:
	"""单张卡牌"""

	def __init__(self, symbol_id: int, row: int, col: int):
		self.symbol_id = symbol_id  # 图案编号 0-8，配对依据
		self.row = row
		self.col = col
		self.is_flipped = False
		self.is_matched = False


class GameModel:
	"""游戏状态与业务逻辑"""

	def __init__(self):
		self.cards: list[Card] = []
		self.flipped_indices: list[int] = []  # 当前翻开的卡牌索引（最多 2）
		self.matched_pairs: int = 0
		self.start_time: float = 0.0
		self.elapsed_time: float = 0.0
		self.state: str = "MENU"  # MENU | PLAYING | GAME_OVER | LEADERBOARD
		self.player_name: str = ""
		self.leaderboard: list[dict] = []
		self._load_leaderboard()

	# ── 游戏流程 ──────────────────────────────────────

	def new_game(self):
		"""开始新一局"""
		self.cards.clear()
		self.flipped_indices.clear()
		self.matched_pairs = 0
		self.start_time = _time.time()
		self.elapsed_time = 0.0
		self.player_name = ""

		# 生成配对并洗牌
		symbol_ids = list(range(TOTAL_PAIRS)) * 2
		random.shuffle(symbol_ids)

		for i, sid in enumerate(symbol_ids):
			row = i // GRID_COLS
			col = i % GRID_COLS
			self.cards.append(Card(sid, row, col))

		self.state = "PLAYING"

	def flip_card(self, index: int) -> str | None:
		"""
		翻开一张卡牌。
		返回值: 'flipped' | 'match' | 'mismatch' | None（非法操作）
		"""
		card = self.cards[index]
		if card.is_flipped or card.is_matched:
			return None
		if len(self.flipped_indices) >= 2:
			return None

		card.is_flipped = True
		self.flipped_indices.append(index)

		if len(self.flipped_indices) == 2:
			c1 = self.cards[self.flipped_indices[0]]
			c2 = self.cards[self.flipped_indices[1]]
			if c1.symbol_id == c2.symbol_id:
				c1.is_matched = True
				c2.is_matched = True
				self.matched_pairs += 1
				self.flipped_indices.clear()
				if self.matched_pairs == TOTAL_PAIRS:
					self.elapsed_time = _time.time() - self.start_time
					self.state = "GAME_OVER"
				return "match"
			return "mismatch"
		return "flipped"

	def unflip_cards(self):
		"""将不匹配的翻开卡牌翻回"""
		for idx in self.flipped_indices:
			self.cards[idx].is_flipped = False
		self.flipped_indices.clear()

	def update_timer(self):
		"""更新游戏计时"""
		if self.state == "PLAYING" and self.start_time:
			self.elapsed_time = _time.time() - self.start_time

	# ── 排行榜持久化 ──────────────────────────────────

	def save_score(self):
		"""保存本轮成绩到排行榜"""
		entry = {
			"name": self.player_name.strip(),
			"time": round(self.elapsed_time, 2),
		}
		self.leaderboard.append(entry)
		self.leaderboard.sort(key=lambda e: e["time"])
		self.leaderboard = self.leaderboard[:20]  # 保留前 20
		self._save_leaderboard()

	def _load_leaderboard(self):
		try:
			path = os.path.join(os.getcwd(), LEADERBOARD_FILE)
			if os.path.exists(path):
				with open(path, "r", encoding="utf-8") as f:
					self.leaderboard = json.load(f)
		except (json.JSONDecodeError, IOError):
			self.leaderboard = []

	def _save_leaderboard(self):
		try:
			path = os.path.join(os.getcwd(), LEADERBOARD_FILE)
			with open(path, "w", encoding="utf-8") as f:
				json.dump(self.leaderboard, f, ensure_ascii=False, indent=2)
		except IOError:
			pass
