import os
import random
import sys

import pygame

SCREEN_WIDTH = 840
SCREEN_HEIGHT = 600
FPS = 60
NOTE_WIDTH = 100
NOTE_HEIGHT = 100
HIT_LINE_Y = 430
SPAWN_INTERVAL = 700
NOTE_TARGET = 18
BUTTON_Y = 500
BUTTON_SIZE = 90

COLORS = {
    'bg': (224, 244, 255),
    'panel': (255, 255, 255),
    'border': (131, 192, 255),
    'text': (15, 41, 94),
    'muted': (93, 121, 168),
    'hit_zone': (71, 145, 255),
    'note_left': (125, 211, 252),
    'note_down': (96, 165, 250),
    'note_up': (56, 189, 248),
    'note_right': (14, 165, 233),
    'button_bg': (242, 248, 255),
    'button_active': (100, 149, 255),
}

LANE_KEYS = [pygame.K_LEFT, pygame.K_DOWN, pygame.K_UP, pygame.K_RIGHT]
LANE_LABELS = ['←', '↓', '↑', '→']
LANE_X = [120, 280, 440, 600]

NOTE_EVENT = pygame.USEREVENT + 1


class Note:
    def __init__(self, lane_index):
        self.lane = lane_index
        self.key = LANE_KEYS[lane_index]
        self.x = LANE_X[lane_index]
        self.y = -NOTE_HEIGHT
        self.hit = False

    def update(self):
        self.y += 4.6

    def draw(self, surface, font):
        color_map = [COLORS['note_left'], COLORS['note_down'], COLORS['note_up'], COLORS['note_right']]
        rect = pygame.Rect(self.x - NOTE_WIDTH // 2, int(self.y), NOTE_WIDTH, NOTE_HEIGHT)
        pygame.draw.rect(surface, color_map[self.lane], rect, border_radius=24)
        pygame.draw.rect(surface, (255, 255, 255), rect, width=4, border_radius=24)
        label = font.render(LANE_LABELS[self.lane], True, (255, 255, 255))
        label_rect = label.get_rect(center=rect.center)
        surface.blit(label, label_rect)

    def is_miss(self):
        return self.y > HIT_LINE_Y + 60 and not self.hit

    def can_hit(self):
        return HIT_LINE_Y - 38 <= self.y <= HIT_LINE_Y + 38


def draw_text(surface, text, size, color, x, y, center=False):
    font = pygame.font.SysFont('Segoe UI', size, bold=True)
    rendered = font.render(text, True, color)
    rect = rendered.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(rendered, rect)


def draw_button(surface, rect, label, active=False):
    pygame.draw.rect(surface, COLORS['button_active'] if active else COLORS['button_bg'], rect, border_radius=20)
    pygame.draw.rect(surface, COLORS['border'], rect, width=2, border_radius=20)
    draw_text(surface, label, 40, COLORS['text'], rect.centerx, rect.centery, center=True)


def main():
    pygame.init()
    try:
        pygame.mixer.init(frequency=44100, size=-16, channels=2)
    except pygame.error:
        pass

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Small Naar Pygame Demo')
    clock = pygame.time.Clock()

    notes = []
    hearts = 3
    combo = 0
    running = True
    state = 'menu'
    active_keys = set()
    active_buttons = [False, False, False, False]
    button_rects = [pygame.Rect(x - BUTTON_SIZE // 2, BUTTON_Y, BUTTON_SIZE, BUTTON_SIZE) for x in LANE_X]
    song_options = ['plan-b.mp3', 'plan_b.mp3', 'PLAN B by SMALL NAAR.mp3', 'song.mp3']
    song_name = 'plan-b.mp3'
    song_loaded = False
    notes_spawned = 0
    notes_completed = 0

    for candidate in song_options:
        if os.path.exists(candidate):
            song_name = candidate
            try:
                pygame.mixer.music.load(song_name)
                song_loaded = True
            except pygame.error:
                song_loaded = False
            break

    pygame.time.set_timer(NOTE_EVENT, SPAWN_INTERVAL)

    def reset_game():
        nonlocal notes, hearts, combo, notes_spawned, notes_completed, active_buttons
        notes = []
        hearts = 3
        combo = 0
        notes_spawned = 0
        notes_completed = 0
        active_buttons = [False, False, False, False]
        pygame.mixer.music.stop()

    def hit_lane(key_index):
        nonlocal combo
        active_buttons[key_index] = True
        key = LANE_KEYS[key_index]
        hit_any = False
        for note in notes:
            if note.key == key and note.can_hit() and not note.hit:
                note.hit = True
                combo += 1
                hit_any = True
                break
        if not hit_any:
            combo = 0

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if state == 'playing':
                        state = 'menu'
                        reset_game()
                    else:
                        running = False
                elif event.key == pygame.K_SPACE and state in ('menu', 'victory', 'game_over'):
                    state = 'playing'
                    reset_game()
                    if song_loaded:
                        pygame.mixer.music.play()
                elif state == 'playing' and event.key in LANE_KEYS:
                    hit_lane(LANE_KEYS.index(event.key))
                    active_keys.add(event.key)

            if event.type == pygame.KEYUP:
                if event.key in active_keys:
                    active_keys.remove(event.key)
                if event.key in LANE_KEYS:
                    active_buttons[LANE_KEYS.index(event.key)] = False

            if event.type == pygame.MOUSEBUTTONDOWN and state == 'playing' and event.button == 1:
                for i, rect in enumerate(button_rects):
                    if rect.collidepoint(event.pos):
                        hit_lane(i)

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                active_buttons = [False, False, False, False]

            if event.type == pygame.FINGERDOWN and state == 'playing':
                touch_x = int(event.x * SCREEN_WIDTH)
                touch_y = int(event.y * SCREEN_HEIGHT)
                for i, rect in enumerate(button_rects):
                    if rect.collidepoint((touch_x, touch_y)):
                        hit_lane(i)

            if event.type == pygame.FINGERUP:
                active_buttons = [False, False, False, False]

            if event.type == NOTE_EVENT and state == 'playing' and notes_spawned < NOTE_TARGET:
                notes.append(Note(random.randrange(len(LANE_KEYS))))
                notes_spawned += 1

        if state == 'playing':
            for note in notes:
                note.update()
            for note in notes[:]:
                if note.is_miss():
                    notes.remove(note)
                    notes_completed += 1
                    combo = 0
                    hearts -= 1
                    if hearts <= 0:
                        state = 'game_over'
                        reset_game()
                        break
                elif note.hit and note.y > HIT_LINE_Y + 20:
                    notes.remove(note)
                    notes_completed += 1

        if state == 'playing' and notes_spawned >= NOTE_TARGET and not notes:
            state = 'victory'
            pygame.mixer.music.stop()

        screen.fill(COLORS['bg'])
        pygame.draw.rect(screen, COLORS['panel'], (40, 40, SCREEN_WIDTH - 80, SCREEN_HEIGHT - 80), border_radius=36)
        pygame.draw.rect(screen, COLORS['border'], (40, 40, SCREEN_WIDTH - 80, SCREEN_HEIGHT - 80), width=4, border_radius=36)

        if state == 'menu':
            draw_text(screen, 'SMALL NAAR', 72, COLORS['text'], SCREEN_WIDTH / 2, 130, center=True)
            draw_text(screen, 'Plan B rhythm demo', 30, COLORS['muted'], SCREEN_WIDTH / 2, 210, center=True)
            draw_text(screen, 'Press SPACE to start the demo', 32, COLORS['hit_zone'], SCREEN_WIDTH / 2, 300, center=True)
            draw_text(screen, 'Touch the buttons or use arrow keys', 24, COLORS['muted'], SCREEN_WIDTH / 2, 360, center=True)
            draw_text(screen, 'Miss a note and lose one heart', 22, COLORS['muted'], SCREEN_WIDTH / 2, 400, center=True)
            hearts_text = ' '.join('♥' for _ in range(hearts))
            draw_text(screen, f'Hearts: {hearts_text}', 24, COLORS['text'], SCREEN_WIDTH / 2, 460, center=True)
            if not song_loaded:
                draw_text(screen, 'No song found. Place plan-b.mp3 or song.mp3 here.', 20, COLORS['muted'], SCREEN_WIDTH / 2, 520, center=True)
        elif state == 'playing':
            draw_text(screen, 'SMALL NAAR', 58, COLORS['text'], 80, 64)
            draw_text(screen, 'Plan B rhythm demo', 24, COLORS['muted'], 80, 132)
            hearts_text = ' '.join('♥' for _ in range(hearts))
            draw_text(screen, f'Hearts: {hearts_text}', 28, COLORS['text'], 80, 190)
            draw_text(screen, f'Progress: {notes_completed}/{NOTE_TARGET}', 28, COLORS['text'], 340, 190)
            draw_text(screen, f'Song: {song_name}', 20, COLORS['muted'], 80, 232)

            pygame.draw.line(screen, COLORS['hit_zone'], (70, HIT_LINE_Y), (SCREEN_WIDTH - 70, HIT_LINE_Y), 6)
            pygame.draw.line(screen, (255, 255, 255), (70, HIT_LINE_Y - 8), (SCREEN_WIDTH - 70, HIT_LINE_Y - 8), 2)
            pygame.draw.line(screen, (255, 255, 255), (70, HIT_LINE_Y + 8), (SCREEN_WIDTH - 70, HIT_LINE_Y + 8), 2)

            for i, x in enumerate(LANE_X):
                lane_rect = pygame.Rect(x - NOTE_WIDTH // 2, 240, NOTE_WIDTH, 220)
                pygame.draw.rect(screen, (235, 245, 255), lane_rect, border_radius=28)
                pygame.draw.rect(screen, COLORS['border'], lane_rect, width=2, border_radius=28)
                label = pygame.font.SysFont('Segoe UI', 44, bold=True).render(LANE_LABELS[i], True, COLORS['muted'])
                label_rect = label.get_rect(center=(x, 520))
                screen.blit(label, label_rect)

            for note in notes:
                note.draw(screen, pygame.font.SysFont('Segoe UI', 42, bold=True))

            for i, rect in enumerate(button_rects):
                draw_button(screen, rect, LANE_LABELS[i], active=active_buttons[i])

            draw_text(screen, 'Press ESC to return to menu', 22, COLORS['muted'], 80, SCREEN_HEIGHT - 70)
            if not song_loaded:
                draw_text(screen, 'No song loaded. Notes still appear for demo play.', 20, COLORS['muted'], 80, SCREEN_HEIGHT - 40)
        elif state == 'victory':
            draw_text(screen, 'VICTORY', 72, COLORS['hit_zone'], SCREEN_WIDTH / 2, 220, center=True)
            draw_text(screen, 'You finished the Small Naar demo!', 30, COLORS['text'], SCREEN_WIDTH / 2, 300, center=True)
            draw_text(screen, 'Press SPACE to play again or ESC to quit', 22, COLORS['muted'], SCREEN_WIDTH / 2, 360, center=True)
        elif state == 'game_over':
            draw_text(screen, 'GAME OVER', 68, (220, 70, 70), SCREEN_WIDTH / 2, 220, center=True)
            draw_text(screen, 'You lost all your hearts.', 30, COLORS['text'], SCREEN_WIDTH / 2, 300, center=True)
            draw_text(screen, 'Press SPACE to retry or ESC to quit', 22, COLORS['muted'], SCREEN_WIDTH / 2, 360, center=True)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
