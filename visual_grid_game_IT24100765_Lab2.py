# visual_grid_game.py

import random
import tkinter as tk


class VisualGridHuntGame:

    def __init__(self,
                 width=10,
                 height=10,
                 num_food=10,
                 num_opponents=2,
                 custom_walls=None):

        self.width = width
        self.height = height

        self.agent_pos = [0, 0]

        # Added for Lab 02
        self.direction = "Right"

        if custom_walls is not None:
            self.walls = set(custom_walls)
        else:
            self.walls = {
                (2, 2),
                (2, 3),
                (5, 5),
                (6, 5),
                (3, 7)
            }

        self.food_positions = set()

        while len(self.food_positions) < num_food:
            fx = random.randint(0, self.width - 1)
            fy = random.randint(0, self.height - 1)

            if (
                (fx, fy) != (0, 0)
                and (fx, fy) not in self.walls
            ):
                self.food_positions.add((fx, fy))

        self.opponents = []

        while len(self.opponents) < num_opponents:
            ox = random.randint(0, self.width - 1)
            oy = random.randint(0, self.height - 1)

            if (
                (ox, oy) != (0, 0)
                and (ox, oy) not in self.walls
                and (ox, oy) not in self.food_positions
            ):
                self.opponents.append([ox, oy])

        self.toxic_traps = set()

        while len(self.toxic_traps) < 5:
            tx = random.randint(0, self.width - 1)
            ty = random.randint(0, self.height - 1)

            if (
                (tx, ty) != (0, 0)
                and (tx, ty) not in self.walls
                and (tx, ty) not in self.food_positions
            ):
                self.toxic_traps.add((tx, ty))

        self.score = 0
        self.steps = 0
        self.collision = False

    # --------------------------------------------------
    # PARTIAL OBSERVABILITY (LAB 02)
    # --------------------------------------------------

    def get_percept(self):

        x, y = self.agent_pos

        if self.direction == "Right":
            nx, ny = x + 1, y

        elif self.direction == "Left":
            nx, ny = x - 1, y

        elif self.direction == "Up":
            nx, ny = x, y + 1

        else:
            nx, ny = x, y - 1

        wall_ahead = (
            nx < 0 or
            nx >= self.width or
            ny < 0 or
            ny >= self.height or
            (nx, ny) in self.walls
        )

        food_here = (x, y) in self.food_positions

        return {
            "wall_ahead": wall_ahead,
            "food_here": food_here
        }

    def execute_action(self, action):

        self.steps += 1

        new_pos = list(self.agent_pos)

        if action == "Up":
            new_pos[1] = min(self.height - 1, new_pos[1] + 1)

        elif action == "Down":
            new_pos[1] = max(0, new_pos[1] - 1)

        elif action == "Left":
            new_pos[0] = max(0, new_pos[0] - 1)

        elif action == "Right":
            new_pos[0] = min(self.width - 1, new_pos[0] + 1)

        if tuple(new_pos) in self.walls:
            self.score -= 5
        else:
            self.agent_pos = new_pos

        pos = tuple(self.agent_pos)

        if pos in self.food_positions:
            self.food_positions.remove(pos)
            self.score += 20

        if pos in self.toxic_traps:
            self.score -= 15

        for op in self.opponents:

            move = random.choice(
                ["Up", "Down", "Left", "Right", "Stay"]
            )

            if move == "Up" and op[1] < self.height - 1:
                op[1] += 1

            elif move == "Down" and op[1] > 0:
                op[1] -= 1

            elif move == "Left" and op[0] > 0:
                op[0] -= 1

            elif move == "Right" and op[0] < self.width - 1:
                op[0] += 1

            if op == self.agent_pos:
                self.score -= 50
                self.collision = True

    # --------------------------------------------------
    # AGENT ACTION EXECUTOR
    # --------------------------------------------------

    def execute_agent_action(self, action):

        if action == "TURN_LEFT":

            if self.direction == "Up":
                self.direction = "Left"

            elif self.direction == "Left":
                self.direction = "Down"

            elif self.direction == "Down":
                self.direction = "Right"

            else:
                self.direction = "Up"

        elif action == "TURN_RIGHT":

            if self.direction == "Up":
                self.direction = "Right"

            elif self.direction == "Right":
                self.direction = "Down"

            elif self.direction == "Down":
                self.direction = "Left"

            else:
                self.direction = "Up"

        elif action == "MOVE_FORWARD":

            self.execute_action(self.direction)

        elif action == "SUCK":

            if tuple(self.agent_pos) in self.food_positions:
                self.food_positions.remove(tuple(self.agent_pos))
                self.score += 20

    def is_done(self):

        return (
            len(self.food_positions) == 0
            or self.steps >= 60
            or self.collision
        )


# ==================================================
# SIMPLE REFLEX AGENT
# ==================================================

class SimpleReflexAgent:

    def sense_and_act(self, percept):

        if percept["food_here"]:
            return "SUCK"

        elif percept["wall_ahead"]:
            return "TURN_LEFT"

        else:
            return "MOVE_FORWARD"


# ==================================================
# MODEL BASED AGENT
# ==================================================

class ModelBasedAgent:

    def __init__(self):

        self.last_action = None

    def sense_and_act(self, percept):

        if percept["food_here"]:

            action = "SUCK"

        elif percept["wall_ahead"]:

            if self.last_action == "TURN_LEFT":
                action = "TURN_RIGHT"
            else:
                action = "TURN_LEFT"

        else:

            action = "MOVE_FORWARD"

        self.last_action = action

        return action


class GridGameGUI:

    def __init__(self,
                 root,
                 width=10,
                 height=10,
                 num_food=12,
                 num_opponents=2,
                 walls=None):

        self.root = root
        self.root.title("IT3012 Practical 02")

        self.env = VisualGridHuntGame(
            width=width,
            height=height,
            num_food=num_food,
            num_opponents=num_opponents,
            custom_walls=walls
        )

        # -----------------------------------------
        # SIMPLE REFLEX AGENT
        # -----------------------------------------

        self.agent = SimpleReflexAgent()

        # -----------------------------------------
        # FOR MODEL BASED AGENT:
        # Comment above line and use below
        # self.agent = ModelBasedAgent()
        # -----------------------------------------

        max_canvas_dim = 600

        self.cell_size = max(
            20,
            min(
                max_canvas_dim // self.env.width,
                max_canvas_dim // self.env.height
            )
        )

        canvas_w = self.env.width * self.cell_size
        canvas_h = self.env.height * self.cell_size

        self.canvas = tk.Canvas(
            root,
            width=canvas_w,
            height=canvas_h,
            bg="white"
        )

        self.canvas.pack()

        self.label = tk.Label(
            root,
            text="Score: 0 | Steps: 0",
            font=("Arial", 14)
        )

        self.label.pack(pady=10)

        self.btn = tk.Button(
            root,
            text="Start Simulation",
            command=self.run_loop,
            font=("Arial", 12),
            bg="#000066",
            fg="white"
        )

        self.btn.pack(pady=5)

        self.draw_grid()

    def draw_grid(self):

        self.canvas.delete("all")

        for x in range(self.env.width):
            for y in range(self.env.height):

                x1 = x * self.cell_size
                y1 = (self.env.height - 1 - y) * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                color = (
                    "#64748b"
                    if (x, y) in self.env.walls
                    else "#f1f5f9"
                )

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline="#cbd5e1"
                )

        for fx, fy in self.env.food_positions:

            offset = self.cell_size * 0.25

            x1 = fx * self.cell_size + offset
            y1 = (
                (self.env.height - 1 - fy)
                * self.cell_size
                + offset
            )

            self.canvas.create_oval(
                x1,
                y1,
                x1 + self.cell_size * 0.5,
                y1 + self.cell_size * 0.5,
                fill="#f59e0b"
            )

        ax, ay = self.env.agent_pos

        offset = self.cell_size * 0.15

        x1 = ax * self.cell_size + offset
        y1 = (
            (self.env.height - 1 - ay)
            * self.cell_size
            + offset
        )

        self.canvas.create_oval(
            x1,
            y1,
            x1 + self.cell_size * 0.7,
            y1 + self.cell_size * 0.7,
            fill="#000066"
        )

    def run_loop(self):

        self.btn.config(state="disabled")

        def step():

            if not self.env.is_done():

                percept = self.env.get_percept()

                action = self.agent.sense_and_act(percept)

                self.env.execute_agent_action(action)

                self.draw_grid()

                self.label.config(
                    text=f"Score: {self.env.score} | "
                         f"Steps: {self.env.steps} | "
                         f"Action: {action}"
                )

                self.root.after(250, step)

            else:

                self.label.config(
                    text=f"Finished! Final Score: {self.env.score}"
                )

                self.btn.config(state="normal")

        step()


if __name__ == "__main__":

    root = tk.Tk()

    app = GridGameGUI(
        root,
        width=12,
        height=12,
        num_food=15,
        num_opponents=0
    )

    root.mainloop()