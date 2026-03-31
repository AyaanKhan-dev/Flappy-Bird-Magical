import random
import sys
import pygame
import math
import json
import os
from pygame.locals import *

# --- CONFIGURATION ---
FPS = 32
SCREENWIDTH = 0
SCREENHEIGHT = 0
SCREEN = None
GROUNDY = 0
GAME_SPRITES = {}
GAME_SOUNDS = {}
GAME_MASKS = {}
PLAYER = 'gallery/sprites/flappy-bird.png'
BACKGROUND = 'gallery/sprites/flappy-bg.png'
PIPE = 'gallery/sprites/flappy-pipe.png'
MISSILE_IMG = 'gallery/sprites/missile.png'
DRONE_IMG = 'gallery/sprites/drone.png'


# --- JSON HIGH SCORE FUNCTIONS ---
def get_high_score():
    if not os.path.exists('data.json'):
        return 0
    try:
        with open('data.json', 'r') as f:
            data = json.load(f)
            return data.get('high_score', 0)
    except:
        return 0


def save_high_score(new_score):
    data = {'high_score': new_score}
    with open('data.json', 'w') as f:
        json.dump(data, f)


def welcomeScreen():
    playerx = int(SCREENWIDTH / 5)
    playery = int((SCREENHEIGHT - GAME_SPRITES['player'].get_height()) / 2)
    high_score = get_high_score()
    font = pygame.font.SysFont('Arial', 35, bold=True)
    hs_text = font.render(f"BEST: {high_score}", True, (255, 255, 255))

    while True:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            elif event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                pygame.event.clear()
                return

        SCREEN.blit(GAME_SPRITES['background'], (0, 0))
        SCREEN.blit(GAME_SPRITES['player'], (playerx, playery))
        SCREEN.blit(GAME_SPRITES['message'], (int(SCREENWIDTH * 0.15), int(SCREENHEIGHT * 0.13)))
        SCREEN.blit(GAME_SPRITES['base'], (0, GROUNDY))
        SCREEN.blit(hs_text, (SCREENWIDTH // 2 - hs_text.get_width() // 2, 20))

        pygame.display.update()
        FPSCLOCK.tick(FPS)


def isCollide(px, py, up_pipes, low_pipes, mx, my, m_active, dx, dy, d_active, bombs, brown_dots):
    if py >= GROUNDY - GAME_SPRITES['player'].get_height() or py < 0:
        GAME_SOUNDS['hit'].play()
        return True

    bird_mask = GAME_MASKS['player']

    if m_active and bird_mask.overlap(GAME_MASKS['missile'], (int(mx - px), int(my - py))):
        GAME_SOUNDS['hit'].play()
        return True

    if d_active and bird_mask.overlap(GAME_MASKS['drone'], (int(dx - px), int(dy - py))):
        GAME_SOUNDS['hit'].play()
        return True

    for bomb in bombs:
        if bird_mask.overlap(GAME_MASKS['bomb'], (int(bomb['x'] - px), int(bomb['y'] - py))):
            GAME_SOUNDS['hit'].play()
            return True

    for dot in brown_dots:
        dot_rect = pygame.Rect(dot['x'], dot['y'], 12, 12)
        bird_rect = GAME_SPRITES['player'].get_rect(topleft=(px, py))
        if bird_rect.colliderect(dot_rect):
            GAME_SOUNDS['hit'].play()
            return True

    for pipe in up_pipes:
        if bird_mask.overlap(GAME_MASKS['pipe_up'], (int(pipe['x'] - px), int(pipe['y'] - py))):
            GAME_SOUNDS['hit'].play()
            return True
    for pipe in low_pipes:
        if bird_mask.overlap(GAME_MASKS['pipe_low'], (int(pipe['x'] - px), int(pipe['y'] - py))):
            GAME_SOUNDS['hit'].play()
            return True

    return False


def mainGame():
    score = 0
    playerx = int(SCREENWIDTH / 5)
    playery = int(SCREENHEIGHT / 2)

    pipeVelX = -9
    playerVelY = -9
    playerMaxVelY = 12
    playerAccY = 1.2
    playerFlapAccv = -10
    playerFlapped = False

    missile_x, missile_y, missile_vel, missile_active = -100, 0, -25, False
    drone_x, drone_y, drone_vel, drone_active = -100, 0, -17.5, False

    bombs = []
    brown_dots = []

    newPipe1 = getRandomPipe()
    newPipe2 = getRandomPipe()
    upperPipes = [newPipe1[0], newPipe2[0]]
    lowerPipes = [newPipe1[1], newPipe2[1]]
    upperPipes[0]['x'] = SCREENWIDTH + 300
    lowerPipes[0]['x'] = SCREENWIDTH + 300
    upperPipes[1]['x'] = SCREENWIDTH + 300 + (SCREENWIDTH / 2)
    lowerPipes[1]['x'] = SCREENWIDTH + 300 + (SCREENWIDTH / 2)

    while True:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                playerVelY = playerFlapAccv
                playerFlapped = True
                GAME_SOUNDS['wing'].play()

        if not missile_active and random.randint(1, 80) == 1:
            missile_active, missile_x = True, SCREENWIDTH + 50
            missile_y = random.randint(50, int(GROUNDY - 50))

        if not drone_active and random.randint(1, 750) == 1:
            drone_active, drone_x = True, SCREENWIDTH + 50
            drone_y = random.randint(50, int(GROUNDY - 150))

        if drone_active and random.randint(1, 35) == 1:
            target_x = playerx + GAME_SPRITES['player'].get_width() / 2
            target_y = playery + GAME_SPRITES['player'].get_height() / 2

            start_x = drone_x + 20
            start_y = drone_y + 40

            dx_diff = target_x - start_x
            dy_diff = target_y - start_y
            dist = math.hypot(dx_diff, dy_diff)

            if dist != 0:
                bullet_speed = 10
                vx = (dx_diff / dist) * bullet_speed
                vy = (dy_diff / dist) * bullet_speed
                bombs.append({'x': start_x, 'y': start_y, 'vx': vx + pipeVelX, 'vy': vy})

        if isCollide(playerx, playery, upperPipes, lowerPipes, missile_x, missile_y,
                     missile_active, drone_x, drone_y, drone_active, bombs, brown_dots):
            hi = get_high_score()
            if score > hi:
                save_high_score(score)
            return

        if playerVelY < playerMaxVelY and not playerFlapped:
            playerVelY += playerAccY
        if playerFlapped: playerFlapped = False
        playery += playerVelY

        for i in range(len(upperPipes)):
            upperPipes[i]['x'] += pipeVelX
            lowerPipes[i]['x'] += pipeVelX
            upperPipes[i]['tick'] += 0.08
            lowerPipes[i]['tick'] += 0.08
            offset = math.sin(upperPipes[i]['tick']) * 15
            upperPipes[i]['y'] = upperPipes[i]['base_y'] + offset
            lowerPipes[i]['y'] = lowerPipes[i]['base_y'] + offset

            if lowerPipes[i]['has_dot'] and not lowerPipes[i]['dot_fired']:
                if lowerPipes[i]['x'] < SCREENWIDTH:
                    brown_dots.append({'x': lowerPipes[i]['x'] + 30, 'y': lowerPipes[i]['y'], 'velY': -10})
                    lowerPipes[i]['dot_fired'] = True

        if missile_active:
            missile_x += missile_vel
            if missile_x < -100: missile_active = False

        if drone_active:
            drone_x += drone_vel
            if drone_x < -100: drone_active = False

        # --- UPDATE RED DOTS ---
        for b in bombs:
            b['x'] += b['vx']
            b['y'] += b['vy']
        bombs = [b for b in bombs if -50 < b['x'] < SCREENWIDTH + 50 and -50 < b['y'] < GROUNDY]

        for dot in brown_dots:
            dot['y'] += dot['velY']
            dot['x'] += pipeVelX
        brown_dots = [dot for dot in brown_dots if dot['y'] > -20 and dot['x'] > -20]

        for pipe in upperPipes:
            pipeMidPos = pipe['x'] + GAME_SPRITES['pipe'][0].get_width() / 2
            if pipeMidPos <= playerx + GAME_SPRITES['player'].get_width() / 2 < pipeMidPos + abs(pipeVelX):
                score += 1
                GAME_SOUNDS['point'].play()

        if 0 < upperPipes[0]['x'] < abs(pipeVelX) + 1:
            newpipe = getRandomPipe()
            upperPipes.append(newpipe[0])
            lowerPipes.append(newpipe[1])
        if upperPipes[0]['x'] < -GAME_SPRITES['pipe'][0].get_width():
            upperPipes.pop(0)
            lowerPipes.pop(0)

        SCREEN.blit(GAME_SPRITES['background'], (0, 0))
        for up, low in zip(upperPipes, lowerPipes):
            SCREEN.blit(GAME_SPRITES['pipe'][0], (up['x'], up['y']))
            SCREEN.blit(GAME_SPRITES['pipe'][1], (low['x'], low['y']))

        for dot in brown_dots:
            pygame.draw.circle(SCREEN, (139, 69, 19), (int(dot['x']), int(dot['y'])), 6)

        SCREEN.blit(GAME_SPRITES['base'], (0, GROUNDY))
        if missile_active: SCREEN.blit(GAME_SPRITES['missile'], (missile_x, missile_y))
        if drone_active: SCREEN.blit(GAME_SPRITES['drone'], (drone_x, drone_y))

        for b in bombs:
            pygame.draw.circle(SCREEN, (255, 0, 0), (int(b['x']), int(b['y'])), 8)

        SCREEN.blit(GAME_SPRITES['player'], (playerx, playery))

        myDigits = [int(x) for x in list(str(score))]
        width = sum(GAME_SPRITES['numbers'][d].get_width() for d in myDigits)
        Xoffset = (SCREENWIDTH - width) / 2
        for digit in myDigits:
            SCREEN.blit(GAME_SPRITES['numbers'][digit], (Xoffset, SCREENHEIGHT * 0.12))
            Xoffset += GAME_SPRITES['numbers'][digit].get_width()

        pygame.display.update()
        FPSCLOCK.tick(FPS)


def getRandomPipe():
    pipeHeight = GAME_SPRITES['pipe'][0].get_height()
    gap = SCREENHEIGHT / 2.8
    y2 = gap + random.randrange(0, int(SCREENHEIGHT - (SCREENHEIGHT - GROUNDY) - 1.2 * gap))
    base_y_up = -pipeHeight + y2 - gap
    base_y_low = y2
    start_tick = random.uniform(0, 5)
    has_dot = random.randint(1, 25) == 1

    return [
        {'x': SCREENWIDTH + 10, 'y': base_y_up, 'base_y': base_y_up, 'tick': start_tick, 'has_dot': False,
         'dot_fired': False},
        {'x': SCREENWIDTH + 10, 'y': base_y_low, 'base_y': base_y_low, 'tick': start_tick, 'has_dot': has_dot,
         'dot_fired': False}
    ]


if __name__ == "__main__":
    pygame.init()
    FPSCLOCK = pygame.time.Clock()
    info = pygame.display.Info()
    SCREENWIDTH, SCREENHEIGHT = info.current_w, info.current_h
    SCREEN = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT), pygame.FULLSCREEN)
    GROUNDY = SCREENHEIGHT * 0.8

    GAME_SPRITES['background'] = pygame.transform.smoothscale(pygame.image.load(BACKGROUND).convert(),
                                                              (SCREENWIDTH, SCREENHEIGHT))
    p_img = pygame.transform.smoothscale(pygame.image.load(PLAYER).convert_alpha(),
                                         (int(SCREENWIDTH * 0.2), int(SCREENHEIGHT * 0.2)))
    GAME_SPRITES['player'] = p_img
    GAME_MASKS['player'] = pygame.mask.from_surface(p_img)

    m_img = pygame.transform.smoothscale(pygame.image.load(MISSILE_IMG).convert_alpha(),
                                         (int(SCREENWIDTH * 0.1), int(SCREENHEIGHT * 0.05)))
    GAME_SPRITES['missile'] = m_img
    GAME_MASKS['missile'] = pygame.mask.from_surface(m_img)

    try:
        d_img = pygame.transform.smoothscale(pygame.image.load(DRONE_IMG).convert_alpha(),
                                             (int(SCREENWIDTH * 0.1), int(SCREENHEIGHT * 0.07)))
        GAME_SPRITES['drone'] = d_img
        GAME_MASKS['drone'] = pygame.mask.from_surface(d_img)
    except:
        GAME_SPRITES['drone'] = m_img
        GAME_MASKS['drone'] = GAME_MASKS['missile']

    b_surf = pygame.Surface((20, 20), pygame.SRCALPHA)
    pygame.draw.circle(b_surf, (255, 0, 0), (10, 10), 8)
    GAME_SPRITES['bomb'] = b_surf
    GAME_MASKS['bomb'] = pygame.mask.from_surface(b_surf)

    pipe_img = pygame.transform.smoothscale(pygame.image.load(PIPE).convert_alpha(),
                                            (int(SCREENWIDTH * 0.1), int(SCREENHEIGHT * 0.7)))
    GAME_SPRITES['pipe'] = (pygame.transform.rotate(pipe_img, 180), pipe_img)
    GAME_MASKS['pipe_up'] = pygame.mask.from_surface(GAME_SPRITES['pipe'][0])
    GAME_MASKS['pipe_low'] = pygame.mask.from_surface(GAME_SPRITES['pipe'][1])

    GAME_SPRITES['base'] = pygame.transform.smoothscale(
        pygame.image.load('gallery/sprites/flappy-base.png').convert_alpha(),
        (SCREENWIDTH, int(SCREENHEIGHT - GROUNDY)))
    GAME_SPRITES['message'] = pygame.transform.smoothscale(
        pygame.image.load('gallery/sprites/startend.png').convert_alpha(),
        (int(SCREENWIDTH * 0.5), int(SCREENHEIGHT * 0.4)))

    GAME_SPRITES['numbers'] = {}
    for i in range(10):
        name = f'gallery/sprites/flappy-{i}.png' if i != 6 else 'gallery/sprites/flappy-six.png'
        img = pygame.image.load(name).convert_alpha()
        GAME_SPRITES['numbers'][i] = pygame.transform.smoothscale(img, (int(
            img.get_width() * (SCREENHEIGHT * 0.08 / img.get_height())), int(SCREENHEIGHT * 0.08)))

    GAME_SOUNDS['hit'] = pygame.mixer.Sound('gallery/audio/flappy-bird-hit-sound.mp3')
    GAME_SOUNDS['point'] = pygame.mixer.Sound('gallery/audio/point.mp3')
    GAME_SOUNDS['wing'] = pygame.mixer.Sound('gallery/audio/flap.mp3')

    while True:
        welcomeScreen()
        mainGame()