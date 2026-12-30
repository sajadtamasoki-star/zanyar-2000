
from kivy.app import App
from kivy.clock import Clock
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.graphics import Color, Rectangle, Ellipse, RoundedRectangle
from kivy.core.window import Window
from kivy.metrics import dp
import random


class ZanyarGame(FloatLayout):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.distance = 0
        self.coins = 0
        self.speed = 260
        self.player_y = 0
        self.velocity = 0
        self.jumping = False
        self.game_over = False
        self.obstacles = []
        self.spawn_timer = 0

        self.logo = Label(
            text="[b][color=00D9FF]ZANYAR[/color][/b] [color=FFD700]2000[/color]",
            markup=True,
            font_size="25sp",
            size_hint=(1, None),
            height=dp(55),
            pos_hint={"top": 1}
        )
        self.add_widget(self.logo)

        self.info = Label(
            text="DISTANCE: 0 / 2000 m",
            font_size="16sp",
            color=(1, 1, 1, 1),
            size_hint=(1, None),
            height=dp(35),
            pos_hint={"top": 0.91}
        )
        self.add_widget(self.info)

        self.message = Label(
            text="TAP TO JUMP",
            font_size="20sp",
            bold=True,
            color=(1, 0.85, 0.2, 1),
            size_hint=(1, None),
            height=dp(55),
            pos_hint={"center_x": 0.5, "center_y": 0.72}
        )
        self.add_widget(self.message)

        self.reset_game()
        Clock.schedule_interval(self.update, 1 / 60)

    def reset_game(self):
        self.distance = 0
        self.coins = 0
        self.speed = 260
        self.player_y = 0
        self.velocity = 0
        self.jumping = False
        self.game_over = False
        self.obstacles = []
        self.spawn_timer = 1
        self.message.text = "TAP TO JUMP"

    def jump(self):
        if self.game_over:
            self.reset_game()
            return

        if not self.jumping:
            self.velocity = 620
            self.jumping = True

    def on_touch_down(self, touch):
        self.jump()
        return True

    def stage(self):
        return min(4, int(self.distance // 500) + 1)

    def update(self, dt):
        if self.game_over:
            return

        width = self.width
        height = self.height

        if width <= 0 or height <= 0:
            return

        ground = height * 0.20
        player_x = width * 0.16
        player_size = min(width, height) * 0.075

        self.distance += self.speed * dt / width * 30
        self.speed = 260 + self.distance * 0.10

        if self.distance >= 2000:
            self.distance = 2000
            self.game_over = True
            self.message.text = "YOU WON! TAP TO PLAY AGAIN"

        self.velocity -= 1500 * dt
        self.player_y += self.velocity * dt

        if self.player_y <= 0:
            self.player_y = 0
            self.velocity = 0
            self.jumping = False

        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.obstacles.append({
                "x": width + 30,
                "w": player_size * 0.65,
                "h": random.uniform(
                    player_size * 0.65,
                    player_size * 1.15
                )
            })
            self.spawn_timer = random.uniform(1.1, 1.8)

        for obstacle in self.obstacles:
            obstacle["x"] -= self.speed * dt

        self.obstacles = [
            o for o in self.obstacles
            if o["x"] > -50
        ]

        px = player_x
        py = ground + self.player_y

        for obstacle in self.obstacles:
            ox = obstacle["x"]
            oy = ground
            ow = obstacle["w"]
            oh = obstacle["h"]

            if (
                px + player_size * 0.75 > ox
                and px + player_size * 0.2 < ox + ow
                and py + player_size * 0.8 > oy
                and py + player_size * 0.15 < oy + oh
            ):
                self.game_over = True
                self.message.text = "GAME OVER - TAP TO RESTART"

        stage = self.stage()
        self.info.text = (
            f"DISTANCE: {int(self.distance)} / 2000 m"
            f"     STAGE: {stage}/4"
            f"     COINS: {self.coins}"
        )

        self.draw_scene(
            width, height, ground,
            player_x, player_size, py
        )

    def draw_scene(self, width, height, ground,
                   player_x, player_size, player_y):

        stage = self.stage()

        backgrounds = [
            (0.04, 0.08, 0.20, 1),
            (0.18, 0.08, 0.25, 1),
            (0.04, 0.20, 0.18, 1),
            (0.22, 0.08, 0.08, 1)
        ]

        self.canvas.clear()

        with self.canvas:
            Color(*backgrounds[stage - 1])
            Rectangle(pos=(0, 0), size=(width, height))

            # Ground
            Color(0.10, 0.65, 0.35, 1)
            Rectangle(pos=(0, 0), size=(width, ground))

            Color(0.25, 0.25, 0.30, 1)
            Rectangle(
                pos=(0, ground - dp(5)),
                size=(width, dp(5))
            )

            # Stage marker
            Color(0.1, 0.8, 1, 0.8)
            Rectangle(
                pos=(width * 0.05, ground * 0.45),
                size=(width * 0.9 * self.distance / 2000, dp(5))
            )

            # Obstacles
            for obstacle in self.obstacles:
                Color(1, 0.18, 0.12, 1)
                RoundedRectangle(
                    pos=(obstacle["x"], ground),
                    size=(obstacle["w"], obstacle["h"]),
                    radius=[dp(5)]
                )

            # Zanyar character
            Color(1, 1, 1, 1)
            Ellipse(
                pos=(player_x, player_y),
                size=(player_size, player_size)
            )

            # Red scarf
            Color(1, 0.08, 0.12, 1)
            Rectangle(
                pos=(
                    player_x + player_size * 0.65,
                    player_y + player_size * 0.48
                ),
                size=(player_size * 0.8, player_size * 0.16)
            )

            # Character face
            Color(0.05, 0.08, 0.15, 1)
            Ellipse(
                pos=(
                    player_x + player_size * 0.62,
                    player_y + player_size * 0.62
                ),
                size=(player_size * 0.12, player_size * 0.12)
            )


class ZanyarApp(App):

    def build(self):
        self.title = "ZANYAR 2000"
        return ZanyarGame()


if __name__ == "__main__":
    ZanyarApp().run()
