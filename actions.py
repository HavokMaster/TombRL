import pydirectinput as pyd
import time

#Action-Key mapping
FORWARD = "w"
BACKWARD = "s"
RIGHT = "d"
LEFT = "a"
JUMP = "k"
DODGE = "l"
SHOOT = "i"
LOCK = "j"
RELOAD = "f3"

def reload_game():
    pyd.press(RELOAD)  # Press F3 to reload the game

def stop():
    pyd.keyUp(FORWARD)
    pyd.keyUp(BACKWARD)
    pyd.keyUp(RIGHT)
    pyd.keyUp(LEFT)

def forward():
    pyd.keyUp(BACKWARD)
    pyd.keyDown(FORWARD)

def backward():
    pyd.keyUp(FORWARD)
    pyd.keyDown(BACKWARD)

def right():
    pyd.keyUp(LEFT)
    pyd.keyDown(RIGHT)

def left():
    pyd.keyUp(RIGHT)
    pyd.keyDown(LEFT)

def shoot():
    pyd.press(SHOOT)

def lock():
    pyd.press(LOCK)

def jump():
    pyd.press(JUMP)

def dodge():
    pyd.press(DODGE)

def take_action(action):
    move, evasion, shooting, lockon = action
    taken_actions = []
    #Mapping for movement
    # 0 = idle
    # 1 = forward
    # 2 = backward
    # 3 = left
    # 4 = right
    if move == 0:
        stop()
        taken_actions.append("idle")
    elif move == 1:
        forward()
        taken_actions.append("forward")
    elif move == 2:
        backward()
        taken_actions.append("backward")
    elif move == 3:
        left()
        taken_actions.append("left")
    elif move == 4:
        right()
        taken_actions.append("right")
    
    #Mapping for evasion
    # 0 = nothing
    # 1 = jump
    # 2 = dodge
    if evasion == 1:
        jump()
        taken_actions.append("jump")
    elif evasion == 2:
        dodge()
        taken_actions.append("dodge")

    #Mapping for shooting
    # 0 = no shooting
    # 1 = shooting
    if shooting == 1:
        shoot()
        taken_actions.append("shoot")
    
    #Mapping for lockon
    # 0 = no lock
    # 1 = lock
    if lockon == 1:
        lock()
        taken_actions.append("lock")
    
    return taken_actions