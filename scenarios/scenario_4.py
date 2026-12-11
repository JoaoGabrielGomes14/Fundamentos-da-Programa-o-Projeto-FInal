##make a game where we introduce the new class as a stationary object, we will add button to draw points on the screen
#then connect those points into a new phisical object, and apply phisics to that object, the point is that the user will have
#to draw a shape that helps them hit the targets. kinda like brain lines
from graphics import Circle, GraphicsError, Line, Point, Rectangle, Text, update
from config.loader import load_scenario
from config.types_config import BallSettings
from graphical_logic.classes import Ball, Button, Character, PhysicalBody, Target
from scenarios.scenario_1 import draw_bow


def run_scenario_4() -> None:
    scenario = load_scenario("scenario4")
    window = scenario.window.make_window()
    if scenario.character is None or scenario.targets is None or scenario.build_area is None:
        raise ValueError("scenario 4 is missing character, targets or build_area in the config")
    physics = scenario.physics
    hud = scenario.hud
    fps: int = physics["fps"]
    frame_time: float = 1 / fps
    ground_y: float = physics["ground_y"]
    restitution: float = physics["restitution"]
    max_points: int = physics["max_points"]
    min_point_distance: float = physics["min_point_distance"]
    x_min, x_max = scenario.window.x_min, scenario.window.x_max
    build_x_min, build_y_min, build_x_max, build_y_max = scenario.build_area

    ball_settings = BallSettings(
        radius=physics["ball_radius"],
        color=physics["ball_color"],
        physical_body=False,
        gravity=physics["gravity"],
        substeps=physics["substeps"],
        collides=True
    )

    build_box = Rectangle(Point(build_x_min, build_y_min), Point(build_x_max, build_y_max))  #where the user can put points
    build_box.setOutline(hud["build_area_color"])
    build_box.draw(window)

    buttons: dict[str, Button] = {}
    for button_settings in scenario.buttons:
        buttons[button_settings.id] = Button(window, button_settings)
    buttons["done"].deactivate()

    character = Character(window, scenario.character)
    targets: list[Target] = []
    for target_number in range(scenario.targets.count):
        targets.append(Target(window, scenario.targets))

    shapes: list[PhysicalBody] = []
    for wall_points in scenario.walls:
        shapes.append(PhysicalBody(window, list(wall_points), hud["wall_color"], restitution))

    message = Text(Point(*hud["message_position"]), f"Clica na zona azul para por pontos (max {max_points}), depois Pronto")
    message.setTextColor(hud["message_color"])
    message.draw(window)
    score = Text(Point(*hud["score_position"]), "Tiros: 0   Acertos: 0   Pontos: 0")
    score.setTextColor(hud["message_color"])
    score.draw(window)

    #setting of the arrow, same as scenario 1
    angle: float = physics["initial_angle"]
    speed: float = physics["initial_speed"]
    angle_step: float = physics["step_angle"]
    speed_step: float = physics["step_speed"]
    speed_min: float = physics["min_speed"]
    speed_max: float = physics["max_speed"]
    arrow_scale: float = physics["scale_arrow"]
    origin = Point(*character.hand())
    arrow = draw_bow(window, origin, angle, speed, arrow_scale, hud["aim_color"], None)

    state = "building"   #building -> playing -> won
    points: list[tuple[float, float]] = []
    preview: list[Circle | Line] = []   #the dots and lines shown while the user is choosing points
    player_shape: PhysicalBody | None = None
    shots = 0
    hits = 0
    flying: list[Ball] = []
    window.update()

    while True:
        try:
            click = window.checkMouse()
            key = window.checkKey()
        except GraphicsError:
            return
        if buttons["quit"].clicked(click):
            break

        if buttons["clear"].clicked(click):
            for drawing in preview:
                drawing.undraw()
            preview = []
            points = []
            if player_shape is not None:
                player_shape.undraw()
                shapes.remove(player_shape)
                player_shape = None
            buttons["done"].deactivate()
            if state == "playing":
                state = "building"
                message.setText(f"Clica na zona azul para por pontos (max {max_points}), depois Pronto")
            score.setText(f"Tiros: {shots}   Acertos: {hits}   Pontos: {len(points)}")

        elif state == "building":
            if buttons["undo"].clicked(click) and len(points) > 0:
                preview.pop().undraw()   #the dot of the last point
                points.pop()
                if len(points) > 0:
                    preview.pop().undraw()   #the line that went to that point

            elif buttons["done"].clicked(click):
                for drawing in preview:
                    drawing.undraw()
                preview = []
                player_shape = PhysicalBody(window, points, hud["shape_color"], restitution)
                shapes.append(player_shape)
                state = "playing"
                message.setText("Setas para mirar, espaco para disparar")

            elif click is not None and len(points) < max_points:
                click_x, click_y = click.getX(), click.getY()
                inside = build_x_min <= click_x <= build_x_max and build_y_min <= click_y <= build_y_max
                far_enough = True
                if len(points) > 0:
                    last_x, last_y = points[-1]
                    far_enough = abs(click_x - last_x) + abs(click_y - last_y) >= min_point_distance  #two equal points would make an edge with length 0
                if inside and far_enough:
                    if len(points) > 0:
                        edge = Line(Point(*points[-1]), click)
                        edge.setOutline(hud["point_color"])
                        edge.draw(window)
                        preview.append(edge)
                    dot = Circle(click, physics["point_radius"])
                    dot.setFill(hud["point_color"])
                    dot.draw(window)
                    preview.append(dot)
                    points.append((click_x, click_y))

            if state == "building":
                if len(points) >= 3:
                    buttons["done"].activate()
                else:
                    buttons["done"].deactivate()
            else:
                buttons["done"].deactivate()
            score.setText(f"Tiros: {shots}   Acertos: {hits}   Pontos: {len(points)}")

        changed = False
        if key == "Up":
            angle = min(180, angle + angle_step)
            changed = True
        elif key == "Down":
            angle = max(0, angle - angle_step)
            changed = True
        elif key == "Right":
            speed = min(speed_max, speed + speed_step)
            changed = True
        elif key == "Left":
            speed = max(speed_min, speed - speed_step)
            changed = True
        elif key == "space" and state == "playing":
            flying.append(Ball(window, ball_settings, Point(*character.hand()), angle, speed))
            shots += 1
            score.setText(f"Tiros: {shots}   Acertos: {hits}   Pontos: {len(points)}")

        if changed:
            arrow = draw_bow(window, origin, angle, speed, arrow_scale, hud["aim_color"], arrow)

        for ball in flying[:]:
            ball.update(frame_time, shapes)

            #out of the window or touched the ground = miss
            if ball.x < x_min - ball.radius or ball.x > x_max + ball.radius or ball.y - ball.radius <= ground_y:
                ball.undraw()
                flying.remove(ball)
                continue

            for target in targets:
                if target.hit_by(ball.x, ball.y, ball.radius):
                    target.hide()
                    hits += 1
                    score.setText(f"Tiros: {shots}   Acertos: {hits}   Pontos: {len(points)}")

        if state == "playing":
            all_hit = True
            for target in targets:
                if target.visible:
                    all_hit = False
            if all_hit:
                state = "won"
                message.setText(f"Ganhaste! Tiros: {shots}   Pontos: {len(points)}")

        try:
            update(fps)
        except GraphicsError:
            return
    window.close()
