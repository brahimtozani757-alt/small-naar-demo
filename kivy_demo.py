import os
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget

LANE_LABELS = ['←', '↓', '↑', '→']
NOTE_TARGET = 18
SPAWN_INTERVAL = 0.65
NOTE_SPEED = 260

NOTE_COLORS = [
    (0.49, 0.83, 0.95, 1),
    (0.38, 0.65, 0.98, 1),
    (0.22, 0.74, 0.97, 1),
    (0.05, 0.65, 0.91, 1),
]

class NoteWidget(Button):
    def __init__(self, lane, **kwargs):
        super().__init__(**kwargs)
        self.lane = lane
        self.size_hint = (None, None)
        self.size = (dp(82), dp(82))
        self.text = LANE_LABELS[lane]
        self.font_size = dp(38)
        self.bold = True
        self.background_normal = ''
        self.background_color = NOTE_COLORS[lane]
        self.color = (1, 1, 1, 1)


class KivyDemo(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.state = 'menu'
        self.hearts = 3
        self.notes = []
        self.notes_spawned = 0
        self.notes_completed = 0
        self.spawn_timer = 0
        self.song_name = 'plan-b.mp3'
        self.sound = None
        self.load_sound()

        self.background = Widget()
        self.add_widget(self.background)

        self.title_label = Label(
            text='SMALL NAAR',
            font_size=dp(48),
            bold=True,
            color=(0.06, 0.18, 0.37, 1),
            size_hint=(1, None),
            height=dp(60),
            pos_hint={'center_x': 0.5, 'top': 0.98},
        )
        self.add_widget(self.title_label)

        self.sub_label = Label(
            text='Plan B rhythm demo',
            font_size=dp(24),
            color=(0.36, 0.47, 0.65, 1),
            size_hint=(1, None),
            height=dp(40),
            pos_hint={'center_x': 0.5, 'top': 0.92},
        )
        self.add_widget(self.sub_label)

        self.info_label = Label(
            text='Press PLAY to start',
            font_size=dp(20),
            color=(0.22, 0.34, 0.62, 1),
            size_hint=(1, None),
            height=dp(34),
            pos_hint={'center_x': 0.5, 'top': 0.84},
        )
        self.add_widget(self.info_label)

        self.play_button = Button(
            text='PLAY',
            size_hint=(None, None),
            size=(dp(180), dp(70)),
            pos_hint={'center_x': 0.5, 'top': 0.74},
            background_normal='',
            background_color=(0.25, 0.56, 0.98, 1),
            color=(1, 1, 1, 1),
            font_size=dp(24),
            bold=True,
            on_press=self.start_game,
        )
        self.add_widget(self.play_button)

        self.hearts_label = Label(
            text='Hearts: ♥♥♥',
            font_size=dp(22),
            color=(0.06, 0.18, 0.37, 1),
            size_hint=(1, None),
            height=dp(30),
            pos_hint={'center_x': 0.5, 'top': 0.18},
        )
        self.add_widget(self.hearts_label)

        self.progress_label = Label(
            text='Progress: 0/18',
            font_size=dp(20),
            color=(0.36, 0.47, 0.65, 1),
            size_hint=(1, None),
            height=dp(28),
            pos_hint={'center_x': 0.5, 'top': 0.13},
        )
        self.add_widget(self.progress_label)

        self.song_label = Label(
            text=f'Song: {self.song_name}',
            font_size=dp(18),
            color=(0.36, 0.47, 0.65, 1),
            size_hint=(1, None),
            height=dp(24),
            pos_hint={'center_x': 0.5, 'top': 0.085},
        )
        self.add_widget(self.song_label)

        self.message_label = Label(
            text='Touch the arrows or use arrow keys',
            font_size=dp(18),
            color=(0.25, 0.56, 0.98, 1),
            size_hint=(1, None),
            height=dp(26),
            pos_hint={'center_x': 0.5, 'y': 0.22},
        )
        self.add_widget(self.message_label)

        self.button_layout = []
        button_spacing = (Window.width - dp(360)) / 5
        for i in range(4):
            btn = Button(
                text=LANE_LABELS[i],
                size_hint=(None, None),
                size=(dp(84), dp(84)),
                pos=(button_spacing + i * (dp(84) + button_spacing), dp(16)),
                background_normal='',
                background_color=NOTE_COLORS[i],
                color=(1, 1, 1, 1),
                font_size=dp(36),
                bold=True,
                on_press=lambda btn, lane=i: self.on_lane_press(lane),
            )
            self.button_layout.append(btn)
            self.add_widget(btn)

        self.hit_line_y = dp(240)
        Clock.schedule_interval(self.update, 1 / 60)
        Window.bind(on_key_down=self.on_key_down)
        Window.bind(on_resize=self.on_resize)
        self.on_resize(Window, Window.width, Window.height)

    def load_sound(self):
        for filename in ['plan-b.mp3', 'plan_b.mp3', 'PLAN B by SMALL NAAR.mp3', 'song.mp3']:
            if os.path.exists(filename):
                self.song_name = filename
                self.sound = SoundLoader.load(filename)
                break

    def start_game(self, *args):
        self.state = 'playing'
        self.hearts = 3
        self.notes = []
        self.notes_spawned = 0
        self.notes_completed = 0
        self.spawn_timer = 0
        self.play_button.disabled = True
        self.play_button.opacity = 0
        if self.sound:
            self.sound.stop()
            self.sound.play()
        self.update_labels()

    def on_lane_press(self, lane):
        if self.state == 'playing':
            self.hit_lane(lane)

    def on_key_down(self, window, key, scancode, codepoint, modifiers):
        if key == 27:
            if self.state == 'playing':
                self.state = 'menu'
                self.play_button.disabled = False
                self.play_button.opacity = 1
                if self.sound:
                    self.sound.stop()
                self.update_labels()
        if self.state == 'playing':
            mapping = {276: 0, 274: 1, 273: 2, 275: 3}
            if key in mapping:
                self.hit_lane(mapping[key])

    def hit_lane(self, lane):
        hit_zone_min = self.hit_line_y - dp(40)
        hit_zone_max = self.hit_line_y + dp(40)
        for note in list(self.notes):
            if note.lane == lane and hit_zone_min <= note.y <= hit_zone_max:
                self.notes.remove(note)
                self.remove_widget(note)
                self.notes_completed += 1
                self.message_label.text = 'Hit! Keep going!'
                break
        else:
            self.hearts -= 1
            self.message_label.text = 'Missed! Heart lost.'
            if self.hearts <= 0:
                self.state = 'game_over'
                self.play_button.disabled = False
                self.play_button.opacity = 1
                if self.sound:
                    self.sound.stop()
        self.update_labels()

    def spawn_note(self):
        lane = random.randrange(len(LANE_LABELS))
        note = NoteWidget(lane=lane)
        note.x = self.hit_x(lane) - note.width / 2
        note.y = Window.height
        self.notes.append(note)
        self.add_widget(note)

    def hit_x(self, lane):
        spacing = (Window.width - dp(360)) / 5
        return spacing + lane * (dp(84) + spacing) + dp(42)

    def update(self, dt):
        if self.state == 'playing':
            self.spawn_timer += dt
            if self.spawn_timer >= SPAWN_INTERVAL and self.notes_spawned < NOTE_TARGET:
                self.spawn_note()
                self.notes_spawned += 1
                self.spawn_timer = 0

            for note in list(self.notes):
                note.y -= NOTE_SPEED * dt
                note.pos = (note.x, note.y)
                if note.y + note.height < self.hit_line_y - dp(40):
                    self.notes.remove(note)
                    self.remove_widget(note)
                    self.hearts -= 1
                    self.notes_completed += 1
                    self.message_label.text = 'Missed note!'
                    if self.hearts <= 0:
                        self.state = 'game_over'
                        self.play_button.disabled = False
                        self.play_button.opacity = 1
                        if self.sound:
                            self.sound.stop()
            if self.notes_spawned >= NOTE_TARGET and not self.notes and self.state == 'playing':
                self.state = 'victory'
                self.play_button.disabled = False
                self.play_button.opacity = 1
                if self.sound:
                    self.sound.stop()
                self.message_label.text = 'Victory!'

        self.update_labels()

    def update_labels(self):
        if self.state == 'menu':
            self.info_label.text = 'Press PLAY to start the demo'
            self.message_label.text = 'Touch the arrows or use arrow keys'
        elif self.state == 'playing':
            self.info_label.text = 'Hit the notes on the line below'
        elif self.state == 'victory':
            self.info_label.text = 'VICTORY! You finished the demo.'
        elif self.state == 'game_over':
            self.info_label.text = 'GAME OVER. Press PLAY to retry.'

        self.hearts_label.text = 'Hearts: ' + '♥' * max(self.hearts, 0)
        self.progress_label.text = f'Progress: {self.notes_completed}/{NOTE_TARGET}'
        self.song_label.text = f'Song: {self.song_name}'

    def on_resize(self, window, width, height):
        spacing = (width - dp(360)) / 5
        for i, btn in enumerate(self.button_layout):
            btn.pos = (spacing + i * (dp(84) + spacing), dp(16))
        for note in self.notes:
            note.x = self.hit_x(note.lane) - note.width / 2
            note.pos = (note.x, note.y)


class KivyDemoApp(App):
    def build(self):
        Window.clearcolor = (0.89, 0.96, 1, 1)
        return KivyDemo()


if __name__ == '__main__':
    KivyDemoApp().run()
