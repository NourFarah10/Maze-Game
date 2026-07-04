import tkinter as tk #GUI library

CELL_SIZE = 80
PLAYER_COLOR = "#4F8EF7"
GOAL_COLOR = "#2ECC71"
PATH_COLOR = "#A3F7BF"
HINT_COLOR = "#FFD93D"
BUTTON_NORMAL_COLOR = "orange"
BUTTON_HOVER_COLOR = "yellow"

# ---------- Maze ----------
maze = [
    [0, 1, 1, 1, 1, 1, 1, 1],
    [0, 0, 0, 0, 1, 0, 0, 1],
    [1, 1, 1, 0, 1, 0, 1, 1],
    [1, 0, 0, 0, 0, 0, 1, 1],
    [1, 0, 1, 1, 1, 0, 0, 1],
    [1, 0, 0, 0, 1, 1, 0, 1],
    [1, 1, 1, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 0, 0]
]

start = (0, 0)
goal = (7, 7)
player_pos = list(start)

# ---------- BFS Graph Functions ----------
def mazeToGraph(maze):
    rows, cols = len(maze), len(maze[0])
    graph = {}
    for r in range(rows):
        for c in range(cols):
            if maze[r][c] == 0:  # open space
                neighbors = []
                for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and maze[nr][nc] == 0:
                        neighbors.append((nr,nc))
                graph[(r,c)] = neighbors
    return graph

def breadthFirstSearchMaze(graph, start, goal):
    queue = [(start, [start])] # node, path to the node
    visited = set()
    while queue:
        vertex, path = queue.pop(0)
        if vertex == goal:
            return path
        if vertex in visited:
            continue
        visited.add(vertex)
        for child in graph[vertex]:
            if child not in visited:
                queue.append((child, path + [child]))
    return None

graph = mazeToGraph(maze)

# ---------- Tkinter Setup ----------
root = tk.Tk() #container of GUI
root.title("Maze Game with BFS")

canvas = tk.Canvas(root, width=len(maze[0])*CELL_SIZE, height=len(maze)*CELL_SIZE)
canvas.pack()

player_obj = None #player circle
game_over = False
hint_obj = None
path_objs = []
win_text_obj = None
restart_button_obj = None
animating = False

# ---------- Draw Maze ----------
def draw_maze():
    canvas.delete("all")
    for r in range(len(maze)):
        for c in range(len(maze[0])):
            if maze[r][c] == 1:
                color = "black" 
            else:
                color = "white"
            canvas.create_rectangle(c*CELL_SIZE, r*CELL_SIZE, (c+1)*CELL_SIZE, (r+1)*CELL_SIZE, fill=color, outline="gray") #drwas each cell

    gr, gc = goal
    canvas.create_rectangle(gc*CELL_SIZE, gr*CELL_SIZE, (gc+1)*CELL_SIZE, (gr+1)*CELL_SIZE, fill=GOAL_COLOR, outline="gray")

# ---------- Draw Player ----------
def draw_player():
    global player_obj
    if player_obj:
        canvas.delete(player_obj)
    r, c = player_pos
    player_obj = canvas.create_oval(c*CELL_SIZE+20, r*CELL_SIZE+20,
                                    (c+1)*CELL_SIZE-20, (r+1)*CELL_SIZE-20,
                                    fill=PLAYER_COLOR)

draw_maze()
draw_player()

# ---------- Restart Button ----------
def draw_restart_button():
    global restart_button_obj
    restart_button_obj = canvas.create_rectangle(CELL_SIZE*1.5, CELL_SIZE*2.5,
                                                CELL_SIZE*2.5, CELL_SIZE*3.5,
                                                fill=BUTTON_NORMAL_COLOR, tags="restart_btn")
    canvas.create_text(CELL_SIZE*2, CELL_SIZE*3, text="Restart", font=("Arial", 14), tags="restart_text")
    canvas.tag_bind("restart_btn", "<Button-1>", restart_game)
    canvas.tag_bind("restart_text", "<Button-1>", restart_game)
    canvas.tag_bind("restart_btn", "<Enter>", on_hover)
    canvas.tag_bind("restart_btn", "<Leave>", on_leave)
    canvas.tag_bind("restart_text", "<Enter>", on_hover)
    canvas.tag_bind("restart_text", "<Leave>", on_leave)

def on_hover(event):
    canvas.itemconfig(restart_button_obj, fill=BUTTON_HOVER_COLOR)

def on_leave(event):
    canvas.itemconfig(restart_button_obj, fill=BUTTON_NORMAL_COLOR)

# ---------- Restart Game ----------
def restart_game(event=None):
    global player_pos, game_over, hint_obj, path_objs, win_text_obj, restart_button_obj, animating
    player_pos = list(start)
    game_over = False
    animating = False
    if hint_obj:
        canvas.delete(hint_obj)
    hint_obj = None
    for obj in path_objs:
        canvas.delete(obj)
    path_objs.clear()
    if win_text_obj:
        canvas.delete(win_text_obj)
        win_text_obj = None
    if restart_button_obj:
        canvas.delete(restart_button_obj)
        restart_button_obj = None
    draw_maze()
    draw_player()

# ---------- Player Movement ----------
def move_player(event):
    global game_over, hint_obj, path_objs, win_text_obj, restart_button_obj
    if game_over:
        return
    dir_map = {
        "Up": (-1, 0),
        "Down": (1, 0),
        "Left": (0, -1),
        "Right": (0, 1)
    }
    if event.keysym not in dir_map:
        return
    dr, dc = dir_map[event.keysym]
    nr = player_pos[0] + dr
    nc = player_pos[1] + dc
    if not (0 <= nr < len(maze) and 0 <= nc < len(maze[0])): return
    if maze[nr][nc] == 1: return
    player_pos[0], player_pos[1] = nr, nc
    draw_player()

    # Clear previous hint and path
    if hint_obj:
        canvas.delete(hint_obj)
    hint_obj = None
    for obj in path_objs:
        canvas.delete(obj)
    path_objs.clear()

    # Check win
    if (nr, nc) == goal:
        game_over = True

        # Compute BFS shortest path from start to goal
        path = breadthFirstSearchMaze(graph, start, goal)
        print("Shortest Path from Start to Goal:", path)

        canvas.create_text(CELL_SIZE*2, CELL_SIZE*2, text="YOU WIN!", fill="red", font=("Arial", 30))
        print()
        draw_restart_button()

# ---------- Hint (Next BFS Step) ----------
def show_hint():
    global hint_obj
    if game_over:
        return
    path = breadthFirstSearchMaze(graph, tuple(player_pos), goal)
    if path and len(path) > 1:
        next_r, next_c = path[1]
        if hint_obj:
            canvas.delete(hint_obj)
        blink_hint(next_r, next_c, 0)

def blink_hint(r, c, count):
    global hint_obj
    if count >= 6:
        return
    if count % 2 == 0:
        hint_obj = canvas.create_rectangle(c*CELL_SIZE+10, r*CELL_SIZE+10,
                                        (c+1)*CELL_SIZE-10, (r+1)*CELL_SIZE-10,
                                        fill=HINT_COLOR, stipple="gray50")
    else:
        canvas.delete(hint_obj)
        hint_obj = None
    canvas.after(300, lambda: blink_hint(r, c, count+1))

# ---------- Full BFS Path Animation ----------
def show_full_path_animated():
    global animating
    if game_over or animating:
        return
    animating = True
    path = breadthFirstSearchMaze(graph, tuple(player_pos), goal)
    if path and len(path) > 1:
        animate_path(path[1:])

def animate_path(path_list, index=0):
    global path_objs, animating
    if index >= len(path_list):
        animating = False
        return
    r, c = path_list[index]
    obj = canvas.create_rectangle(c*CELL_SIZE+20, r*CELL_SIZE+20,
                                (c+1)*CELL_SIZE-20, (r+1)*CELL_SIZE-20,
                                fill=PATH_COLOR, stipple="gray50")
    path_objs.append(obj)
    canvas.after(200, lambda: animate_path(path_list, index+1))

# ---------- Key Bindings ----------
root.bind("<Up>", move_player)
root.bind("<Down>", move_player)
root.bind("<Left>", move_player)
root.bind("<Right>", move_player)

# ---------- Hint & Full Path Buttons ----------
hint_button = tk.Button(root, text="Hint", command=show_hint)
hint_button.pack(pady=5)
full_path_button = tk.Button(root, text="Show Full Path", command=show_full_path_animated)
full_path_button.pack(pady=5)

root.mainloop()