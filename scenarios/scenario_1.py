#first implement logic in classes for the charachter and the target. there is already the settings.
#OK :)
import math
from graphics import GraphicsError, Line, Point, Text, update
from graphical_logic.classes import Button, Character, Target, Ball
from config.types_config import BallSettings 
from config.loader import load_scenario
from graphical_logic.trajectory_math import draw_bow
 
 
def run_scenario_1()-> None:
    scenario = load_scenario("scenario1")
    window = scenario.window.make_window()
    if scenario.character is None or scenario.targets is None :
        raise ValueError("scenario 1 is missing characters and target in the config, go check it :()")
    physics = scenario.physics 
    hud = scenario.hud 
    fps: int = physics ["fps"]
    inv_fps : float = 1/fps #thats the duration of each frame generate in this scenario, it may be useful i guess...
    ground_y : float = physics["ground_y"]
    x_min , x_max = scenario.window.x_min, scenario.window.x_max
   
     
    ball_settings = BallSettings(
        radius = physics["ball_radius"],
        color = physics["ball_color"],
        physical_body = False,
        gravity = physics["gravity"],
        substeps = physics.get("substeps", 4),
        collides = False
        ) 

    

    button = {button.id: Button(window,button) for button in scenario.buttons}
    character =Character(window,scenario.character)
    targets = [Target(window, scenario.targets) for i in range (scenario.targets.count) ]


    score = 0
    score_t = Text(Point(*hud["score_position"]), "Pontos: 0")
    score_t.setTextColor(hud["score_color"])
    score_t.draw(window)


    #setting of the arrow/seta
    angle: float = physics["initial_angle"]
    speed:float = physics["initial_speed"]
    angle_step:float = physics["step_angle"]
    speed_step:float = physics["step_speed"]
    speed_min: float = physics["min_speed"]
    speed_max: float = physics["max_speed"]
    arrow_scale: float = physics ["scale_arrow"]


    origin = Point(*character.hand())  
    arrow = draw_bow(window, origin, angle, speed, arrow_scale,hud["aim_color"], None)

    flying:list[Ball]= []
    on_the_ground:list[Ball]=[]
    window.update()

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
        elif key =="space":
            flying.append(Ball(window, ball_settings,Point(*character.hand()),angle,speed ))

        if changed:
            arrow = draw_bow(window, origin, angle, speed, arrow_scale, hud["aim_color"], arrow)
        #despawn e respawn dos nossos mobs
        for target in targets:
            target.tick(inv_fps)

        for ball in flying[:]:
            ball.update(inv_fps, [])

            # in case that tha ball gets off the limits of the window
            if ball.x < x_min - ball.radius  or ball.x > x_max + ball.radius:
                ball.undraw() 
                flying.remove(ball)
                continue

            #condition in case the ball hits the targets
            hit = next((t for t in targets if t.hit_by(ball.x,ball.y)), None)
            if hit is not None:
                score += 1
                score_t.setText(f"Pontos:{score}")
                hit.respawn()
                ball.undraw()
                flying.remove(ball)
                continue

            #this condition is the one that we have to follow that says that no ball can pass through the floor/ground
            if ball.y - ball.radius <= ground_y:
                dy = ground_y + ball.radius - ball.y
                ball.body.move(0,dy)
                ball.y += dy
                flying.remove(ball)
                on_the_ground.append(ball)
        try:
            update(fps)
        except GraphicsError:
            return 
    window.close()


            


    

