"""游戏控制器层 - 输入处理与流程调度"""

import pygame
from .defines import FLIP_BACK_DELAY_MS


class GameController:
	"""处理用户输入，更新模型状态，驱动游戏流程"""

	def __init__(self, model, view):
		self.model = model
		self.view = view
		self._waiting_unflip = False
		self._unflip_time = 0

	# ── 事件分发 ──────────────────────────────────────

	def handle_event(self, event: pygame.event.Event) -> bool:
		"""处理单条事件，返回 False 表示应退出游戏"""
		if event.type == pygame.QUIT:
			return False

		dispatch = {
			"MENU": self._handle_menu,
			"PLAYING": self._handle_playing,
			"GAME_OVER": self._handle_game_over,
			"LEADERBOARD": self._handle_leaderboard,
		}
		handler = dispatch.get(self.model.state)
		if handler:
			handler(event)
		return True

	# ── 各状态输入 ────────────────────────────────────

	def _handle_menu(self, event):
		if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
			if self.view.btn_start.collidepoint(event.pos):
				self.model.new_game()
			elif self.view.btn_leaderboard.collidepoint(event.pos):
				self.model.state = "LEADERBOARD"

	def _handle_playing(self, event):
		if self._waiting_unflip:
			return
		if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
			idx = self.view.get_card_at(event.pos)
			if idx is not None:
				result = self.model.flip_card(idx)
				if result == "mismatch":
					self._waiting_unflip = True
					self._unflip_time = pygame.time.get_ticks()

	def _handle_game_over(self, event):
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_BACKSPACE:
				self.model.player_name = self.model.player_name[:-1]
			elif event.key == pygame.K_RETURN:
				self._save_and_show_leaderboard()
			else:
				ch = event.unicode
				if ch and ch.isprintable() and len(self.model.player_name) < 12:
					self.model.player_name += ch

		elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
			if self.view.btn_save.collidepoint(event.pos):
				self._save_and_show_leaderboard()
			elif self.view.btn_replay.collidepoint(event.pos):
				self.model.new_game()

	def _handle_leaderboard(self, event):
		if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
			if self.view.btn_back.collidepoint(event.pos):
				self.model.state = "MENU"
		elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
			self.model.state = "MENU"

	# ── 帧更新 ────────────────────────────────────────

	def update(self):
		"""每帧调用，处理时间驱动逻辑"""
		if self.model.state == "PLAYING":
			self.model.update_timer()
			if self._waiting_unflip:
				if pygame.time.get_ticks() - self._unflip_time >= FLIP_BACK_DELAY_MS:
					self.model.unflip_cards()
					self._waiting_unflip = False

	# ── 辅助 ─────────────────────────────────────────

	def _save_and_show_leaderboard(self):
		if self.model.player_name.strip():
			self.model.save_score()
			self.model.state = "LEADERBOARD"
