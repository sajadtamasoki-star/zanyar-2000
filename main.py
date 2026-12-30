
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Ellipse, RoundedRectangle, Line
from kivy.core.window import Window
from random import randint, uniform
from kivy.metrics import dp


class ZanyarGame(Widget):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.state = "ready"
        self.distance = 0
        self.coins = 0
        self.speed = 350
        self.player_y = 0
        self.velocity = 0
        self.ground = 0
        self.obstacles = []
        self.spawn_timer = 0
        self.gravity = 1800
        self.jump_power = 720

        self.logo = Label(
            text="[b]ZANYAR 2000[/b]",
            markup=True,
            font_size="30sp",
            color=(1, 0.85, 0.2, 1),
            size_hint=(1, None),
            height=dp(55),
            pos_hint={"top": 0.99}
        )

        self.info = Label(
            text="DISTANCE: 0 m     STAGE: 1/4",
            font_size="15sp",
            color=(1, 1, 1, 1),
            size_hint=(1, None),
            height=dp(35)
        )

        self.message = Label(
            text="",
            font_size="23sp",
            bold=True,
            color=(1, 1, 1, 1),
            size_hint=(1, None),
            height=dp(120),
            halign="center",
            valign="middle"
        )

        self.add_widget(self.logo)
        self.add_widget(self.info)
        self.add_widget(self.message)

        self.bind(size=self.resize)
        Clock.schedule_interval(self.update, 1 / 60)

    def resize(self, *args):
        self.info.pos = (0, self.height - dp(100))
        self.message.size = (self.width, dp(120))
        self.message.pos = (0, self.height * 0.48)

        if self.player_y == 0:
            self.ground = self.height * 0.19
            self.player_y = self.ground

        self.draw()

    def start_game(self):
        self.state = "playing"
        self.distance = 0
        self.coins = 0
        self.speed = 350
        self.velocity = 0
        self.ground = self.height * 0.19
        self.player_y = self.ground
        self.obstacles = []
        self.spawn_timer = 0
        self.message.text = "RUN!"
        Clock.schedule_once(self.hide_message, 0.8)

    def hide_message(self, dt):
        if self.state == "playing":
            self.message.text = ""

    def jump(self):
        if self.player_y <= self.ground + 2:
            self.velocity = self.jump_power

    def on_touch_down(self, touch):
        if self.state == "ready":
            self.start_game()
            return True

        elif self.state == "gameover":
            self.start_game()
            return True

        elif self.state == "win":
            self.state = "ready"
            self.message.text = "TAP TO PLAY"
            return True

        elif self.state == "playing":
            self.jump()
            return True

        return super().on_touch_down(touch)

    def update(self, dt):
        if self.state != "playing":
            self.draw()
            return

        dt = min(dt, 0.04)

        self.speed = 350 + self.distance * 0.12
        self.distance += self.speed * dt * 0.08

        self.velocity -= self.gravity * dt
        self.player_y += self.velocity * dt

        if self.player_y < self.ground:
            self.player_y = self.ground
            self.velocity = 0

        self.spawn_timer += dt

        interval = max(0.85, 1.5 - self.distance / 2500)

        if self.spawn_timer > interval:
            self.spawn_timer = 0
            self.obstacles.append({
                "x": self.width + 30,
                "h": randint(35, 75),
                "w": randint(28, 42)
            })

        player_x = self.width * 0.22
        player_size = dp(42)

        for obstacle in self.obstacles[:]:
            obstacle["x"] -= self.speed * dt

            if obstacle["x"] < -60:
                self.obstacles.remove(obstacle)
                continue

            hit_x = (
                obstacle["x"] < player_x + player_size - dp(5)
                and obstacle["x"] + obstacle["w"] > player_x + dp(5)
            )

            hit_y = (
                self.player_y < self.ground + obstacle["h"]
            )

            if hit_x and hit_y:
                self.state = "gameover"
                self.message.text = (
                    "GAME OVER\n"
                    "DISTANCE: " + str(int(self.distance)) +
                    " m\nTAP TO RESTART"
                )

        stage = min(4, int(self.distance // 500) + 1)

        self.info.text = (
            "DISTANCE: " + str(int(self.distance)) +
            " m       STAGE: " + str(stage) + "/4"
        )

        if self.distance >= 2000:
            self.state = "win"
            self.message.text = (
                "YOU WIN!\n"
                "ZANYAR 2000\n"
                "TAP TO PLAY AGAIN"
            )

        self.draw()

    def draw(self):
        if self.width <= 0 or self.height <= 0:
            return

        stage = min(4, int(self.distance // 500) + 1)

        backgrounds = [
            (0.08, 0.12, 0.25, 1),
            (0.16, 0.08, 0.28, 1),
            (0.04, 0.20, 0.18, 1),
            (0.28, 0.07, 0.09, 1)
        ]

        self.canvas.clear()

        with self.canvas:
            Color(*backgrounds[stage - 1])
            Rectangle(pos=(0, 0), size=self.size)

            # Stars
            Color(1, 1, 1, 0.65)
            for i in range(18):
                x = (i * 97 + 35) % int(self.width)
                y = self.height * 0.35 + (i * 53) % int(
                    max(1, self.height * 0.55)
                )
                Ellipse(
                    pos=(x, y),
                    size=(dp(2), dp(2))
                )

            # Ground
            self.ground = self.height * 0.19

            Color(0.12, 0.65, 0.32, 1)
            Rectangle(
                pos=(0, 0),
                size=(self.width, self.ground)
            )

            Color(0.65, 0.65, 0.65, 1)
            Rectangle(
                pos=(0, self.ground),
                size=(self.width, dp(4))
            )

            # Progress line
            Color(0, 0.85, 1, 1)
            Rectangle(
                pos=(dp(15), self.height * 0.09),
                size=(
                    max(dp(2), (self.width - dp(30)) *
                        min(1, self.distance / 2000)),
                    dp(4)
                )
            )

            # Obstacles
            for obstacle in self.obstacles:
                Color(0.95, 0.18, 0.12, 1)
                RoundedRectangle(
                    pos=(
                        obstacle["x"],
                        self.ground
                    ),
                    size=(
                        obstacle["w"],
                        obstacle["h"]
                    ),
                    radius=[dp(7)]
                )

            # ZANYAR character
            px = self.width * 0.22
            py = self.player_y
            ps = dp(42)

            # Shadow
            Color(0, 0, 0, 0.25)
            Ellipse(
                pos=(px, self.ground - dp(5)),
                size=(ps, dp(9))
            )

            # Body
            Color(0.95, 0.95, 1, 1)
            Ellipse(
                pos=(px, py),
                size=(ps, ps)
            )

            # Face detail
            Color(0.12, 0.15, 0.22, 1)
            Ellipse(
                pos=(px + ps * 0.62, py + ps * 0.58),
                size=(dp(5), dp(5))
            )

            # Red scarf
            Color(0.95, 0.12, 0.12, 1)
            Rectangle(
                pos=(px - dp(5), py + ps * 0.25),
                size=(ps + dp(10), dp(8))
            )


class ZanyarApp(App):

    def build(self):
        Window.clearcolor = (0.05, 0.05, 0.08, 1)
        game = ZanyarGame()
        game.message.text = "TAP TO PLAY"
        return game


if __name__ == "__main__":
    ZanyarApp().run()
