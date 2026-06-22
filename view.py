"""游戏视图层 - 渲染"""

import math
import pygame
from .defines import (
	SCREEN_WIDTH, SCREEN_HEIGHT,
	CARD_WIDTH, CARD_HEIGHT, CARD_MARGIN,
	GRID_COLS,
	COLOR_BG, COLOR_CARD_BACK, COLOR_CARD_BACK_INNER,
	COLOR_CARD_FRONT, COLOR_CARD_MATCHED, COLOR_CARD_BORDER,
	COLOR_TEXT, COLOR_TEXT_DARK, COLOR_BUTTON, COLOR_BUTTON_HOVER,
	COLOR_GOLD, COLOR_SILVER, COLOR_BRONZE,
	COLOR_INPUT_BG, COLOR_INPUT_BORDER,
	SYMBOL_COLORS,
)


class GameView:
	"""负责所有画面渲染，不包含业务逻辑"""

	def __init__(self, screen: pygame.Surface, model):
		self.screen = screen
		self.model = model

		# 网格起始坐标（居中偏下，给顶部信息栏留空间）
		grid_w = GRID_COLS * (CARD_WIDTH + CARD_MARGIN) - CARD_MARGIN
		grid_h = 3 * (CARD_HEIGHT + CARD_MARGIN) - CARD_MARGIN
		self.grid_x = (SCREEN_WIDTH - grid_w) // 2
		self.grid_y = (SCREEN_HEIGHT - grid_h) // 2 + 35

		# 字体
		self.font_title = pygame.font.Font(None, 62)
		self.font_large = pygame.font.Font(None, 44)
		self.font_medium = pygame.font.Font(None, 32)
		self.font_small = pygame.font.Font(None, 26)
		self.font_symbol = pygame.font.Font(None, 46)

		# 按钮区域（渲染时写入，供 Controller 读取）
		self.btn_start = pygame.Rect(0, 0, 0, 0)
		self.btn_leaderboard = pygame.Rect(0, 0, 0, 0)
		self.btn_save = pygame.Rect(0, 0, 0, 0)
		self.btn_replay = pygame.Rect(0, 0, 0, 0)
		self.btn_back = pygame.Rect(0, 0, 0, 0)

		# 光标闪烁
		self._cursor_visible = True
		self._cursor_timer = 0

	# ── 公共入口 ──────────────────────────────────────

	def render(self, dt_ms: int):
		"""每帧渲染入口"""
		self._update_cursor(dt_ms)

		dispatch = {
			"MENU": self._render_menu,
			"PLAYING": self._render_playing,
			"GAME_OVER": self._render_game_over,
			"LEADERBOARD": self._render_leaderboard,
		}
		fn = dispatch.get(self.model.state, self._render_menu)
		fn()

	def get_card_at(self, pos: tuple[int, int]) -> int | None:
		"""根据鼠标坐标返回卡牌索引，未命中返回 None"""
		for i, card in enumerate(self.model.cards):
			rect = self._card_rect(card)
			if rect.collidepoint(pos):
				return i
		return None

	# ── 各状态渲染 ────────────────────────────────────

	def _render_menu(self):
		self.screen.fill(COLOR_BG)

		# 标题
		title = self.font_title.render("Flip Card Game", True, COLOR_TEXT)
		self.screen.blit(title, title.get_rect(centerx=SCREEN_WIDTH // 2, y=120))

		subtitle = self.font_medium.render("Match all pairs to win!", True, (160, 170, 185))
		self.screen.blit(subtitle, subtitle.get_rect(centerx=SCREEN_WIDTH // 2, y=190))

		mx, my = pygame.mouse.get_pos()

		# 开始游戏按钮
		self.btn_start = pygame.Rect(SCREEN_WIDTH // 2 - 130, 280, 260, 56)
		self._draw_button(self.btn_start, "Start Game", mx, my)

		# 排行榜按钮
		self.btn_leaderboard = pygame.Rect(SCREEN_WIDTH // 2 - 130, 360, 260, 56)
		self._draw_button(self.btn_leaderboard, "Leaderboard", mx, my)

	def _render_playing(self):
		self.screen.fill(COLOR_BG)

		# 顶部信息
		time_surf = self.font_medium.render(
			f"Time: {self.model.elapsed_time:.1f}s", True, COLOR_TEXT
		)
		self.screen.blit(time_surf, (24, 18))

		pairs_surf = self.font_medium.render(
			f"Pairs: {self.model.matched_pairs}/{9}", True, COLOR_TEXT
		)
		self.screen.blit(pairs_surf, (SCREEN_WIDTH - pairs_surf.get_width() - 24, 18))

		# 卡牌
		for card in self.model.cards:
			self._render_card(card)

	def _render_game_over(self):
		self.screen.fill(COLOR_BG)

		# 标题
		title = self.font_title.render("Congratulations!", True, COLOR_GOLD)
		self.screen.blit(title, title.get_rect(centerx=SCREEN_WIDTH // 2, y=70))

		# 用时
		time_surf = self.font_large.render(
			f"Time: {self.model.elapsed_time:.2f}s", True, COLOR_TEXT
		)
		self.screen.blit(time_surf, time_surf.get_rect(centerx=SCREEN_WIDTH // 2, y=150))

		# 输入框提示
		prompt = self.font_medium.render("Enter your name:", True, COLOR_TEXT)
		self.screen.blit(prompt, prompt.get_rect(centerx=SCREEN_WIDTH // 2, y=220))

		# 输入框
		input_rect = pygame.Rect(SCREEN_WIDTH // 2 - 130, 260, 260, 44)
		pygame.draw.rect(self.screen, COLOR_INPUT_BG, input_rect, border_radius=6)
		pygame.draw.rect(self.screen, COLOR_INPUT_BORDER, input_rect, 2, border_radius=6)

		name_text = self.model.player_name
		if self._cursor_visible:
			name_text += "|"
		name_surf = self.font_medium.render(name_text, True, COLOR_TEXT_DARK)
		self.screen.blit(name_surf, (input_rect.x + 12, input_rect.y + 8))

		mx, my = pygame.mouse.get_pos()

		# 保存按钮
		self.btn_save = pygame.Rect(SCREEN_WIDTH // 2 - 130, 330, 260, 50)
		self._draw_button(self.btn_save, "Save & Leaderboard", mx, my)

		# 再来一局按钮
		self.btn_replay = pygame.Rect(SCREEN_WIDTH // 2 - 130, 400, 260, 50)
		self._draw_button(self.btn_replay, "Play Again", mx, my)

	def _render_leaderboard(self):
		self.screen.fill(COLOR_BG)

		title = self.font_title.render("Leaderboard", True, COLOR_TEXT)
		self.screen.blit(title, title.get_rect(centerx=SCREEN_WIDTH // 2, y=30))

		if not self.model.leaderboard:
			hint = self.font_medium.render("No records yet!", True, (160, 170, 185))
			self.screen.blit(hint, hint.get_rect(centerx=SCREEN_WIDTH // 2, y=160))
		else:
			# 表头
			hdr = self.font_medium.render(
				f"{'Rank':>4}    {'Name':<14} {'Time':>8}", True, (180, 190, 200)
			)
			self.screen.blit(hdr, (110, 100))

			pygame.draw.line(self.screen, (80, 90, 110), (110, 132), (710, 132), 1)

			for i, entry in enumerate(self.model.leaderboard[:15]):
				color = COLOR_TEXT
				if i == 0:
					color = COLOR_GOLD
				elif i == 1:
					color = COLOR_SILVER
				elif i == 2:
					color = COLOR_BRONZE

				line = f"{i + 1:>4}    {entry['name']:<14} {entry['time']:>7.2f}s"
				row_surf = self.font_small.render(line, True, color)
				self.screen.blit(row_surf, (110, 142 + i * 28))

		mx, my = pygame.mouse.get_pos()
		self.btn_back = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 80, 200, 50)
		self._draw_button(self.btn_back, "Back", mx, my)

	# ── 卡牌渲染 ─────────────────────────────────────

	def _render_card(self, card):
		rect = self._card_rect(card)

		if card.is_matched:
			# 已配对
			pygame.draw.rect(self.screen, COLOR_CARD_MATCHED, rect, border_radius=8)
			pygame.draw.rect(self.screen, (30, 150, 80), rect, 2, border_radius=8)
			self._draw_symbol(card.symbol_id, rect, alpha=160)
		elif card.is_flipped:
			# 翻开
			pygame.draw.rect(self.screen, COLOR_CARD_FRONT, rect, border_radius=8)
			pygame.draw.rect(self.screen, COLOR_CARD_BORDER, rect, 2, border_radius=8)
			self._draw_symbol(card.symbol_id, rect)
		else:
			# 卡背
			pygame.draw.rect(self.screen, COLOR_CARD_BACK, rect, border_radius=8)
			inner = rect.inflate(-16, -16)
			pygame.draw.rect(self.screen, COLOR_CARD_BACK_INNER, inner, border_radius=5)
			q = self.font_symbol.render("?", True, (140, 155, 180))
			self.screen.blit(q, q.get_rect(center=rect.center))

	def _draw_symbol(self, symbol_id: int, rect: pygame.Rect, alpha: int = 255):
		"""在卡牌区域内绘制图案"""
		cx, cy = rect.center
		color = SYMBOL_COLORS[symbol_id]
		r = 22  # 图案半径

		if symbol_id == 0:  # ● 圆
			pygame.draw.circle(self.screen, color, (cx, cy), r)

		elif symbol_id == 1:  # ■ 方
			pygame.draw.rect(self.screen, color, (cx - r, cy - r, r * 2, r * 2))

		elif symbol_id == 2:  # ▲ 三角
			pts = [(cx, cy - r), (cx - r, cy + r), (cx + r, cy + r)]
			pygame.draw.polygon(self.screen, color, pts)

		elif symbol_id == 3:  # ◆ 菱形
			pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
			pygame.draw.polygon(self.screen, color, pts)

		elif symbol_id == 4:  # ★ 五角星
			pts = []
			for i in range(5):
				a1 = math.radians(90 + i * 72)
				pts.append((cx + r * math.cos(a1), cy - r * math.sin(a1)))
				a2 = math.radians(90 + i * 72 + 36)
				pts.append((cx + r * 0.4 * math.cos(a2), cy - r * 0.4 * math.sin(a2)))
			pygame.draw.polygon(self.screen, color, pts)

		elif symbol_id == 5:  # ✚ 十字
			w = 8
			pygame.draw.rect(self.screen, color, (cx - w, cy - r, w * 2, r * 2))
			pygame.draw.rect(self.screen, color, (cx - r, cy - w, r * 2, w * 2))

		elif symbol_id == 6:  # ♥ 心形
			pygame.draw.circle(self.screen, color, (cx - 10, cy - 7), 13)
			pygame.draw.circle(self.screen, color, (cx + 10, cy - 7), 13)
			pygame.draw.polygon(self.screen, color, [
				(cx - 23, cy - 1), (cx, cy + r), (cx + 23, cy - 1)
			])

		elif symbol_id == 7:  # ⬠ 五边形
			pts = []
			for i in range(5):
				a = math.radians(90 + i * 72)
				pts.append((cx + r * math.cos(a), cy - r * math.sin(a)))
			pygame.draw.polygon(self.screen, color, pts)

		elif symbol_id == 8:  # ⬡ 六边形
			pts = []
			for i in range(6):
				a = math.radians(30 + i * 60)
				pts.append((cx + r * math.cos(a), cy - r * math.sin(a)))
			pygame.draw.polygon(self.screen, color, pts)

	# ── 工具方法 ──────────────────────────────────────

	def _card_rect(self, card) -> pygame.Rect:
		x = self.grid_x + card.col * (CARD_WIDTH + CARD_MARGIN)
		y = self.grid_y + card.row * (CARD_HEIGHT + CARD_MARGIN)
		return pygame.Rect(x, y, CARD_WIDTH, CARD_HEIGHT)

	def _draw_button(self, rect: pygame.Rect, text: str, mx: int, my: int):
		hover = rect.collidepoint(mx, my)
		color = COLOR_BUTTON_HOVER if hover else COLOR_BUTTON
		pygame.draw.rect(self.screen, color, rect, border_radius=8)
		surf = self.font_medium.render(text, True, COLOR_TEXT)
		self.screen.blit(surf, surf.get_rect(center=rect.center))

	def _update_cursor(self, dt_ms: int):
		self._cursor_timer += dt_ms
		if self._cursor_timer >= 500:
			self._cursor_timer -= 500
			self._cursor_visible = not self._cursor_visible
