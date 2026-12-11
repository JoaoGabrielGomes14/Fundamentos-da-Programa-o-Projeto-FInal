import time #for the countdown since the beginning of the simulation
from datetime import datetime
from graphics import Entry, Line, Point, Text, update, GraphicsError
from  config.loader import load_scenario
from config.types_config import BallSettings
from graphical_logic.classes import Button, Character, Target, Ball
from graphical_logic.trajectory_math import draw_bow, scale_to_area
from scenarios.scenario_2 import TRAJECTORIES
import random # i forgot that the trajectories have to be random , sorry...i ll make some changes in the code


def make_a_button(window, scenario):
    buttons = {}
    for settings in scenario.buttons: #for each button in config 
        buttons[settings.id] = Button(window, settings) #creates and saves it by tje id
    return buttons 

def create_text(window, position, message):
    #creates the text/message in the given position ans draw it in the window
    text = Text(Point(position [0], position[1]), message)
    text.draw(window)
    return text 

def save_score(path,name,score, tstart, timesincebegun):
    #creates the file with score, name etc...things that are goind to ve need
    #tstart is the date and hour of the beginnign of the simulation
    date = tstart.strftime("%d/%m/%Y %H,%M,%S" + "\n")
    textline = name + ";" + str(score) + ";" + date + str(round(timesincebegun, 1))
    file = open(path, "a")
    file.write(textline)
    file.close()


def ask_to_save(score):
    scenario = load_scenario("scenario3_save")
    window = scenario.window.make_window()
    buttons = make_a_button(window,scenario)
    hud = scenario.hud
    create_text(window,hud["title_position"], hud["title"])
    create_text(window, hud["score_position"], hud["score_label"] + " " + str(score))

    while True: 
        click = window.getMouse() 
        if buttons["yes"].clicked(click):  
            window.close()  
            return True  
        if buttons["no"].clicked(click):  
            window.close()  
            return False
def ask_name():
    #creates eindow that allows user to put his username
    scenario = load_scenario("scenario3_name")
    window = scenario.window.make_window()
    buttons = make_a_button(window, scenario)
    hud = scenario.hud
    create_text(window, hud["label_position"], hud["label"])
    position = hud["entry_position"]
    entry = Entry(Point(position[0], position[1]), hud["entry_width"])
    entry.draw(window)

    while True:  
        click = window.getMouse()  
        if buttons["save"].clicked(click): 
            name = entry.getText() 
            window.close() 
            return name
def run_scenario_3():
    scenario = load_scenario("scenario3")
    window = scenario.window.make_window()
    if scenario.character is None or scenario.targets is None :
        raise ValueError("scenario 3 is missing characters and target in the config, go check it :()")
    physics = scenario.physics 
    hud = scenario.hud 
    fps: int = physics ["fps"]
    inv_fps : float = 1/fps #thats the duration of each frame generate in this scenario, it may be useful i guess...
    ground_y : float = physics["ground_y"]
    x_min , x_max = scenario.window.x_min, scenario.window.x_max
    area = scenario.trajectory_area
    
    ground = Line(Point(x_min, ground_y), Point(x_max, ground_y))  
    ground.draw(window)

    ball_settings = BallSettings(
            radius = physics["ball_radius"],
            color = physics["ball_color"],
            physical_body = False,
            gravity = physics["gravity"],
            substeps = physics.get("substeps", 4),
            collides = False
            )   

    button = make_a_button(window, scenario)
    character = Character(window, scenario.character)

    names = list(TRAJECTORIES.keys()) #names represents the names of the trajectories 
    random.shuffle(names) 
    targets = []  
    for i in range(scenario.targets.count):  
        make_trajectory = TRAJECTORIES[names[i]]  
        points = scale_to_area(make_trajectory(physics["number_points"]), area)  
        targets.append(Target(window, scenario.targets, points)) 

    score = 0  
    ammo = physics["projectiles"]  
    score_text = create_text(window, hud["score_position"], "Pontos: " + str(score)) 
    ammo_text = create_text(window, hud["ammo_position"], "Projeteis: " + str(ammo))  
    score_text.setTextColor(hud["text_color"]) 
    ammo_text.setTextColor(hud["text_color"]) 

    angle = physics["initial_angle"]  
    speed = physics["initial_speed"] 
    angle_step = physics["step_angle"] 
    speed_step = physics["step_speed"]  
    speed_min = physics["min_speed"] 
    speed_max = physics["max_speed"] 
    arrow_scale = physics["scale_arrow"]

    hand = character.hand() #i did not expect this function to be useful , igot surprise by it 
    origin = Point(hand[0], hand[1])  
    arrow = draw_bow(window, origin, angle, speed, arrow_scale, hud["aim_color"], None)

    flying = []  
    started = datetime.now() 
    start_time = time.time()

    while True :
            try:
                click = window.checkMouse()
                key = window.checkKey() 
            except GraphicsError:
                return
            if button["quit"].clicked(click):
                break
             #controlo para as ajustar os angulos da seta de mira "wasd" ou "cima, baixo, esquerda, direita"
            changed = False
            if key == "Up":
                angle = min(180, angle + angle_step)
                changed = True
            elif key =="Down":
                 angle = max(0, angle - angle_step)
                 changed = True
            elif key == "Right":
                speed = min(speed_max,speed + speed_step)
                changed = True
            elif key == "Left":
                 speed = max (speed_min, speed - speed_step)
                 changed = True
            elif key =="space" and ammo >0:
                 hand = character.hand() 
                 start = Point(hand[0], hand[1])  
                 flying.append(Ball(window, ball_settings, start, angle, speed))  
                 ammo = ammo - 1  
                 ammo_text.setText("Projeteis: " + str(ammo))  
            if changed:
                 arrow = draw_bow(window, origin, angle, speed, arrow_scale, hud["aim_color"], arrow)

            for target in targets:
                 target.step()

            still_flying = []
            for ball in flying:
                 ball.update(inv_fps, [])

                 hit_target = None 
                 for target in targets :
                      if target.hit_by(ball.x, ball.y):
                            hit_target = target #saves the the ball that was hit
                 if hit_target is not None:
                      score = score + 1
                      score_text.setText("Pontos: " + str(score))
                      hit_target.respawn()
                      ball.undraw()
                 elif ball.x < x_min or ball.x > x_max:
                      ball.undraw()
                 elif ball.y - ball.radius <= ground_y:
                      dy = ground_y + ball.radius - ball.y
                      ball.body.move(0, dy)
                      ball.y = ball.y + dy
                 else:
                      still_flying.append(ball)
            flying = still_flying #that way the list will just have ball that are still flying    
            if ammo == 0 and len(flying) == 0:
                 break

            update(fps)

    timesincebegun = time.time()- start_time
    window.close()

    if ask_to_save(score):
         name = ask_name()
         save_score(physics["scores_file"], name, score, started, timesincebegun) 
    #this creates the file with the information
    #i'll test this tomorrow