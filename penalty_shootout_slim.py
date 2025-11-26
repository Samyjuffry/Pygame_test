import pygame, random, sys
pygame.init()

# --- Window / constants ---
Width, Height = 800, 600
screen = pygame.display.set_mode((Width, Height))
pygame.display.set_caption('Penalty Shootout (slim)')
clock = pygame.time.Clock()

WHITE = (255,255,255); GREEN = (34,139,34); BLACK = (0,0,0)

# Ball, goal, keeper sizes
ball_radius = 15
ball_start_y = Height - 80
goal_width, goal_height = 320, 100
goal_x, goal_y = (Width - goal_width)//2, 90
keeper_width, keeper_height = 80, 125
max_shots = 5

# Show the target rectangle box? Set False to keep it invisible during play.
SHOW_TARGET_BOX = False

# Fonts
FONT = pygame.font.SysFont('Times New Roman', 48)
SMALL = pygame.font.SysFont('Times New Roman', 28)

# --- Assets (optional) ---
def try_load(*names):
    for n in names:
        try:
            return pygame.image.load(n).convert_alpha()
        except Exception:
            pass
    return None

BG = try_load('goal_pitch.png')
if BG:
    BG = pygame.transform.smoothscale(BG, (Width, Height))
ball_texture = try_load('ball_texture.png')
keeper_texture = try_load('Goalkeeper.png')

def textured_ball(img, r):
    if not img: return None
    d = r*2
    s = pygame.transform.smoothscale(img, (d,d)).convert_alpha()
    m = pygame.Surface((d,d), pygame.SRCALPHA)
    pygame.draw.circle(m, (255,255,255,255), (r,r), r)
    s.blit(m, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
    return s

BALL_IMG = textured_ball(ball_texture, ball_radius)

# --- Helpers & state ---
def clamp(v,a,b): return max(a, min(b, v))

def reset():
    ball = {'x': Width//2, 'y': ball_start_y, 'vx':0.0, 'vy':0.0, 'moving':False, 'settling':False, 'settle_y':None}
    target = {'x': Width//2, 'y': goal_y + goal_height + 40}
    keeper = {'x': Width//2 - keeper_width//2, 'y': goal_y + goal_height - 10, 'dir':'center', 'moving':False, 'spd':11}
    return ball, target, keeper

ball, target, keeper = reset()
score = 0; shots = 0
state = 'aim'  # aim, flying, result, game_over
message = 'Arrow keys move target, Space shoots'
result_timer = 0; RESULT_DELAY = 900

# --- Movement & physics ---
def choose_keeper_dir(): return random.choice(['left','center','right'])

def start_shot(ball, target, keeper):
    dx, dy = target['x'] - ball['x'], target['y'] - ball['y']
    L = (dx*dx + dy*dy)**0.5 or 1
    speed = 19.0
    ball['vx'] = dx/L*speed; ball['vy'] = dy/L*speed; ball['moving'] = True
    keeper.update({'dir': choose_keeper_dir(), 'moving': True})

def move_keeper(k):
    if not k['moving']: return
    if k['dir']=='left': k['x'] -= k['spd']
    elif k['dir']=='right': k['x'] += k['spd']
    else: k['x'] += random.choice([-2,-1,0,1,2])
    k['x'] = clamp(k['x'], goal_x, goal_x + goal_width - keeper_width)

def update_ball(ball):
    # settling animation: glide to settle_y and stop
    if ball.get('settling'):
        ty = ball.get('settle_y', ball['y']); dy = ty - ball['y']
        speed = max(1.5, min(8.0, abs(ball.get('vy',0)) * 0.12))
        step = speed if abs(dy) > speed else abs(dy)
        ball['y'] += step if dy > 0 else -step
        ball['x'] = clamp(ball['x'], goal_x + ball_radius, goal_x + goal_width - ball_radius)
        if abs(ty - ball['y']) < 1.0:
            ball.update({'y': ty, 'moving': False, 'settling': False, 'vx':0.0, 'vy':0.0})
        return
    if not ball['moving']: return
    ball['x'] += ball['vx']; ball['y'] += ball['vy']

# --- Drawing ---
def draw():
    if BG: screen.blit(BG, (0,0))
    else: screen.fill(GREEN)
    # keeper (image or fallback rect)
    if keeper_texture:
        ks = pygame.transform.smoothscale(keeper_texture, (keeper_width, keeper_height))
        screen.blit(ks, (int(keeper['x']), int(keeper['y'])))
    else:
        pygame.draw.rect(screen, (0,0,255), (int(keeper['x']), int(keeper['y']), keeper_width, keeper_height))
    # target box & cursor (box optional)
    if SHOW_TARGET_BOX:
        pygame.draw.rect(screen, WHITE, (goal_x, goal_y+5, goal_width, goal_height+80-5), 1)
    # target cursor
    pygame.draw.rect(screen, (255,0,0), (int(target['x']-6), int(target['y']-6), 12, 12), 2)
    # ball
    if BALL_IMG: screen.blit(BALL_IMG, (int(ball['x'])-ball_radius, int(ball['y'])-ball_radius))
    else: pygame.draw.circle(screen, (255,255,0), (int(ball['x']), int(ball['y'])), ball_radius)
    # goal outline + HUD
    pygame.draw.rect(screen, (220,220,220), (goal_x, goal_y, goal_width, goal_height), 2)
    screen.blit(FONT.render(f'Score {score} / {shots}', True, BLACK), (16,4))
    screen.blit(SMALL.render(message, True, WHITE), (16, Height-36))
    pygame.display.flip()

# --- Main loop ---
running = True
while running:
    dt = clock.tick(60)
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT: running = False
        if ev.type == pygame.KEYDOWN:
            if state == 'aim' and ev.key == pygame.K_SPACE and shots < max_shots:
                start_shot(ball, target, keeper); state = 'flying'; message = ''
            if state == 'game_over' and ev.key == pygame.K_r:
                score = shots = 0; ball, target, keeper = reset(); state = 'aim'; message = 'Arrow keys move target, Space shoots'

    keys = pygame.key.get_pressed()
    if state == 'aim':
        step = 7
        if keys[pygame.K_LEFT]: target['x'] -= step
        if keys[pygame.K_RIGHT]: target['x'] += step
        if keys[pygame.K_UP]: target['y'] -= step
        if keys[pygame.K_DOWN]: target['y'] += step
        target['x'] = clamp(target['x'], goal_x, goal_x + goal_width)
        target['y'] = clamp(target['y'], goal_y + 5, goal_y + goal_height + 80)

    if state == 'flying':
        update_ball(ball); move_keeper(keeper)
        br = pygame.Rect(int(ball['x']-ball_radius), int(ball['y']-ball_radius), ball_radius*2, ball_radius*2)
        kr = pygame.Rect(int(keeper['x']), int(keeper['y']), keeper_width, keeper_height)
        inside_x = goal_x <= ball['x'] <= goal_x + goal_width
        inside_y = goal_y <= ball['y'] <= goal_y + goal_height + 10
        goal = saved = out = False
        if inside_y:
            if kr.colliderect(br) and inside_x: saved = True
            elif inside_x: goal = True
            else: out = True
        if ball['y'] < 0 or ball['y'] < goal_y - 40:
            if inside_x and not saved: goal = True
            elif not saved: out = True
        if goal or saved or out:
            shots += 1
            if goal: score += 1; message = 'Goal'
            elif saved: message = 'Saved'
            else: message = 'Miss'
            state = 'result'; result_timer = 0
            ball['x'] = clamp(ball['x'], goal_x + ball_radius, goal_x + goal_width - ball_radius)
            if goal:
                settle_y = (goal_y + ball_radius + 2) if ball.get('vy',0) < 0 else (goal_y + goal_height - ball_radius - 2)
                ball.update({'settle_y': settle_y, 'settling': True, 'vx':0.0, 'vy':0.0, 'moving':False})
            else:
                ball.update({'moving':False, 'vx':0.0, 'vy':0.0})
            keeper['moving'] = False

    elif state == 'result':
        result_timer += dt
        if result_timer >= RESULT_DELAY:
            if shots >= max_shots:
                state = 'game_over'; message = f'Final score {score} / {max_shots}  Press R to restart'
            else:
                ball, target, keeper = reset(); state = 'aim'; message = 'Arrow keys move target, Space shoots'

    draw()

pygame.quit(); sys.exit()

def textured_ball(img, r):
    if not img: return None
    d = r*2
    s = pygame.transform.smoothscale(img, (d,d)).convert_alpha()
    m = pygame.Surface((d,d), pygame.SRCALPHA)
    pygame.draw.circle(m, (255,255,255,255), (r,r), r)
    s.blit(m, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
    return s

ball_img = textured_ball(ball_texture, ball_radius)

# --- Helpers & state ---
def clamp(v,a,b): return max(a, min(b, v))

def reset():
    ball = {'x': Width//2, 'y': ball_start_y, 'vx':0.0, 'vy':0.0, 'moving':False, 'settling':False, 'settle_y':None}
    target = {'x': Width//2, 'y': goal_y + goal_height + 40}
    keeper = {'x': Width//2 - keeper_width//2, 'y': goal_y + goal_height - 10, 'dir':'center', 'moving':False, 'spd':11}
    return ball, target, keeper

ball, target, keeper = reset()
score = 0; shots = 0
state = 'aim'  # aim, flying, result, game_over
message = 'Arrow keys move target, Space shoots'
result_timer = 0; RESULT_DELAY = 900

# --- Movement & physics ---
def choose_keeper_dir(): return random.choice(['left','center','right'])

def start_shot(ball, target, keeper):
    dx, dy = target['x'] - ball['x'], target['y'] - ball['y']
    L = (dx*dx + dy*dy)**0.5 or 1
    speed = 19.0
    ball['vx'] = dx/L*speed; ball['vy'] = dy/L*speed; ball['moving'] = True
    keeper.update({'dir': choose_keeper_dir(), 'moving': True})

def move_keeper(k):
    if not k['moving']: return
    if k['dir']=='left': k['x'] -= k['spd']
    elif k['dir']=='right': k['x'] += k['spd']
    else: k['x'] += random.choice([-2,-1,0,1,2])
    k['x'] = clamp(k['x'], goal_x, goal_x + goal_width - keeper_width)

def update_ball(ball):
    # settling animation: glide to settle_y and stop
    if ball.get('settling'):
        ty = ball.get('settle_y', ball['y']); dy = ty - ball['y']
        speed = max(1.5, min(8.0, abs(ball.get('vy',0)) * 0.12))
        step = speed if abs(dy) > speed else abs(dy)
        ball['y'] += step if dy > 0 else -step
        ball['x'] = clamp(ball['x'], goal_x + ball_radius, goal_x + goal_width - ball_radius)
        if abs(ty - ball['y']) < 1.0:
            ball.update({'y': ty, 'moving': False, 'settling': False, 'vx':0.0, 'vy':0.0})
        return
    if not ball['moving']: return
    ball['x'] += ball['vx']; ball['y'] += ball['vy']

# --- Drawing ---
def draw():
    if BG: S.blit(BG, (0,0))
    else: S.fill(GREEN)
    # keeper (image or fallback rect)
    if KEEPER_T:
        ks = pygame.transform.smoothscale(KEEPER_T, (KEEP_W, KEEP_H))
        S.blit(ks, (int(keeper['x']), int(keeper['y'])))
    else:
        pygame.draw.rect(S, (0,0,255), (int(keeper['x']), int(keeper['y']), KEEP_W, KEEP_H))
    # target box & cursor (box optional)
    if SHOW_TARGET_BOX:
        pygame.draw.rect(S, WHITE, (GOAL_X, GOAL_Y+5, GOAL_W, GOAL_H+80-5), 1)
    # when SHOW_TARGET_BOX is False do nothing (rectangle invisible)
    pygame.draw.rect(S, (255,0,0), (int(target['x']-6), int(target['y']-6), 12, 12), 2)
    # ball
    if BALL_IMG: S.blit(BALL_IMG, (int(ball['x'])-R, int(ball['y'])-R))
    else: pygame.draw.circle(S, (255,255,0), (int(ball['x']), int(ball['y'])), R)
    # goal outline + HUD
    pygame.draw.rect(S, (220,220,220), (GOAL_X, GOAL_Y, GOAL_W, GOAL_H), 2)
    S.blit(FONT.render(f'Score {score} / {shots}', True, BLACK), (16,4))
    S.blit(SMALL.render(message, True, WHITE), (16, H-36))
    pygame.display.flip()

# --- Main loop ---
running = True
while running:
    dt = C.tick(60)
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT: running = False
        if ev.type == pygame.KEYDOWN:
            if state == 'aim' and ev.key == pygame.K_SPACE and shots < MAX_SHOTS:
                start_shot(ball, target, keeper); state = 'flying'; message = ''
            if state == 'game_over' and ev.key == pygame.K_r:
                score = shots = 0; ball, target, keeper = reset(); state = 'aim'; message = 'Arrow keys move target, Space shoots'
            # optional: toggle alignment with G (kept out for simplicity)

    keys = pygame.key.get_pressed()
    if state == 'aim':
        step = 7
        if keys[pygame.K_LEFT]: target['x'] -= step
        if keys[pygame.K_RIGHT]: target['x'] += step
        if keys[pygame.K_UP]: target['y'] -= step
        if keys[pygame.K_DOWN]: target['y'] += step
        target['x'] = clamp(target['x'], GOAL_X, GOAL_X + GOAL_W)
        target['y'] = clamp(target['y'], GOAL_Y + 5, GOAL_Y + GOAL_H + 80)

    if state == 'flying':
        update_ball(ball); move_keeper(keeper)
        br = pygame.Rect(int(ball['x']-R), int(ball['y']-R), R*2, R*2)
        kr = pygame.Rect(int(keeper['x']), int(keeper['y']), KEEP_W, KEEP_H)
        inside_x = GOAL_X <= ball['x'] <= GOAL_X + GOAL_W
        inside_y = GOAL_Y <= ball['y'] <= GOAL_Y + GOAL_H + 10
        goal = saved = out = False
        if inside_y:
            if kr.colliderect(br) and inside_x: saved = True
            elif inside_x: goal = True
            else: out = True
        if ball['y'] < 0 or ball['y'] < GOAL_Y - 40:
            if inside_x and not saved: goal = True
            elif not saved: out = True
        if goal or saved or out:
            shots += 1
            if goal: score += 1; message = 'Goal'
            elif saved: message = 'Saved'
            else: message = 'Miss'
            state = 'result'; result_timer = 0
            ball['x'] = clamp(ball['x'], GOAL_X + R, GOAL_X + GOAL_W - R)
            if goal:
                settle_y = (GOAL_Y + R + 2) if ball.get('vy',0) < 0 else (GOAL_Y + GOAL_H - R - 2)
                ball.update({'settle_y': settle_y, 'settling': True, 'vx':0.0, 'vy':0.0, 'moving':False})
            else:
                ball.update({'moving':False, 'vx':0.0, 'vy':0.0})
            keeper['moving'] = False

    elif state == 'result':
        result_timer += dt
        if result_timer >= RESULT_DELAY:
            if shots >= MAX_SHOTS:
                state = 'game_over'; message = f'Final score {score} / {MAX_SHOTS}  Press R to restart'
            else:
                ball, target, keeper = reset(); state = 'aim'; message = 'Arrow keys move target, Space shoots'

    draw()

pygame.quit(); sys.exit()
