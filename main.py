"""游戏主循环 - 组装 MVC 组件"""

import pygame
from .defines import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from .model import GameModel
from .view import GameView
from .controller import GameController


def run():
	"""启动翻牌游戏"""
	pygame.init()
	screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
	pygame.display.set_caption("Flip Card Game")
	clock = pygame.time.Clock()

	model = GameModel()
	view = GameView(screen, model)
	controller = GameController(model, view)

	running = True
	while running:
		dt_ms = clock.tick(FPS)

		for event in pygame.event.get():
			if not controller.handle_event(event):
				running = False

		controller.update()
		view.render(dt_ms)
		pygame.display.flip()

	pygame.quit()

if __name__ == "__main__":
	run()