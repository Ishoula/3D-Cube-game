from ursina import *
import random
import serial, threading

# --------- BLUETOOTH READER ---------
bt = serial.Serial('COM5', 9600)   # <<< CHANGE THIS TO YOUR BLUETOOTH COM PORT
joystick_input = ""

def read_bt():
    global joystick_input
    while True:
        try:
            data = bt.readline().decode().strip()
            if data != "":
                joystick_input = data
        except:
            pass

threading.Thread(target=read_bt, daemon=True).start()

# --------- GAME SETUP ---------
app = Ursina()

# --- PLAYER ---
player = Entity(model='cube', color=color.azure, scale=(0.5,0.5,0.5), position=(0,0.5,0))
player_speed = 5
is_jumping = False
jump_speed = 7
gravity = 9.8
vertical_velocity = 0

# --- CAMERA ---
camera.parent = player
camera.position = (0, 6, -12)
camera.rotation_x = 25
camera.fov = 90

# --- ITEMS & OBSTACLES ---
items = []
obstacles = []
particles = []
score = 0

for _ in range(10):
    x, z = random.randint(-10,10), random.randint(-10,10)
    items.append(Entity(model='cube', color=color.yellow, scale=0.3, position=(x,0.15,z)))

for _ in range(6):
    x, z = random.randint(-10,10), random.randint(-10,10)
    obstacles.append(Entity(model='cube', color=color.red, scale=0.5, position=(x,0.25,z)))

for _ in range(10):
    x, z = random.randint(-10,10), random.randint(-10,10)
    y = random.uniform(1.5,4)
    particles.append(Entity(model='cube', color=color.orange, scale=0.2, position=(x,y,z)))

score_text = Text(text=f"Score: {score}/30", position=(-0.8, 0.45), scale=2)
message_text = Text(text="", position=(0,0), scale=3, origin=(0,0), color=color.green)

# --------- UPDATE LOOP ---------
def update():
    global vertical_velocity, is_jumping, score, joystick_input
    
    move = Vec3(0,0,0)

    # Keyboard OR joystick mapping
    if held_keys['w'] or joystick_input == "W": move += Vec3(0,0,1)
    if held_keys['s'] or joystick_input == "S": move += Vec3(0,0,-1)
    if held_keys['a'] or joystick_input == "A": move += Vec3(-1,0,0)
    if held_keys['d'] or joystick_input == "D": move += Vec3(1,0,0)

    player.position += move * time.dt * player_speed

    # Jump physics
    if is_jumping:
        vertical_velocity -= gravity * time.dt
        player.y += vertical_velocity * time.dt
        if player.y <= 0.5:
            player.y = 0.5
            is_jumping = False
            vertical_velocity = 0
    
    # If joystick sends jump
    if joystick_input == "J" and not is_jumping:
        is_jumping = True
        vertical_velocity = jump_speed

    # Collision with ground items
    for item in items[:]:
        if distance(player.position, item.position) < 1:
            items.remove(item)
            destroy(item)
            score += 1
            score_text.text = f"Score: {score}/30"

    # Collision with air particles
    for p in particles[:]:
        if distance(player.position, p.position) < 0.7:
            particles.remove(p)
            destroy(p)
            score += 1
            score_text.text = f"Score: {score}/30"

    # Obstacles collision
    for ob in obstacles:
        if distance(player.position, ob.position) < 1:
            message_text.text = "❌ GAME OVER! Press R"
            player.speed = 0

    # Win condition
    if score >= 30:
        message_text.text = "✅ YOU WIN! Press R"
        player.speed = 0

# --------- INPUT HANDLER ---------
def input(key):
    global player, score, items, obstacles, particles, is_jumping, vertical_velocity

    if key == 'space' and not is_jumping:
        is_jumping = True
        vertical_velocity = jump_speed

    if key == 'r':
        destroy(player)
        for item in items: destroy(item)
        for ob in obstacles: destroy(ob)
        for p in particles: destroy(p)

        score = 0
        score_text.text = f"Score: {score}/30"
        message_text.text = ""

        # Respawn objects
        items.clear()
        for _ in range(10):
            x, z = random.randint(-10,10), random.randint(-10,10)
            items.append(Entity(model='cube', color=color.yellow, scale=0.3, position=(x,0.15,z)))
        
        obstacles.clear()
        for _ in range(6):
            x, z = random.randint(-10,10), random.randint(-10,10)
            obstacles.append(Entity(model='cube', color=color.red, scale=0.5, position=(x,0.25,z)))

        particles.clear()
        for _ in range(10):
            x, z = random.randint(-10,10), random.randint(-10,10)
            y = random.uniform(1.5,4)
            particles.append(Entity(model='cube', color=color.orange, scale=0.2, position=(x,y,z)))

        player = Entity(model='cube', color=color.azure, scale=(1,1,1), position=(0,0.5,0))
        camera.parent = player
        camera.position = (0, 6, -12)
        camera.rotation_x = 25

app.run()
