
if __name__ == "__main__":
    import pygame
    import time
    import os
    import asyncio

    clock = pygame.time.Clock()

    from game import Game

    #BIG DIRT STAIR CASE!!!!:
    # R.add_rect(500,900,68 * 4,68,1,dirt,dirt)
    # R.add_rect(500,900 + 68,68 * 4,68,2,dirt,dirt)
    # R.add_rect(500,900 + 68 * 2,68 * 4,68,3,dirt,dirt)
    # R.add_rect(500,900 + 68 * 3,68 * 4,68,4,dirt,dirt)
    # R.add_rect(500,900d + 68 * 4,68 * 4,68,5,dirt,dirt)
    # R.add_rect(500,900 + 68 * 5,68 * 4,68,6,dirt,dirt)
    # R.add_rect(500,900 + 68 * 6,68 * 4,68,7,dirt,dirt)
    # R.add_rect(500,900 + 68 * 7,68 * 4,68 * 3,8,dirt,dirt)


    pygame.event.set_grab(True)
    pygame.mouse.set_visible(False)

    async def main():
        game = Game(60,180,os.cpu_count() - 1,1)
        while game.running:
            game.tick()
            await asyncio.sleep(0)


    asyncio.run(main())