import pygame
from game.settings import WIDTH, HEIGHT, FPS, TITLE, BG
from game.entities import World

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    world = World()

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            world.handle_event(event)

        world.update(dt)
        screen.fill(BG)
        world.draw(screen)
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()