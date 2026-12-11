#scenario 4 , one new class, phisical boayd, we draw the body and then it interatics with otehr bojects such as ball:wq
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
    display = scenario.hud
    frames_per_second: int = physics["fps"]
    frame_time: float = 1 / frames_per_second
    restitution: float = physics["restitution"]
    maximum_points: int = physics["maximum_points"]
    minimum_point_distance: float = physics["minimum_point_distance"]
    window_left = scenario.window.x_min
    window_right = scenario.window.x_max
    build_left, build_bottom, build_right, build_top = scenario.build_area

    ball_settings = BallSettings(
        radius=physics["ball_radius"],
        color=physics["ball_color"],
        physical_body=False,
        gravity=physics["gravity"],
        substeps=physics["substeps"],
        collides=True
    )

    build_box = Rectangle(Point(build_left, build_bottom), Point(build_right, build_top))
    build_box.setOutline(display["build_area_color"])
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
        shapes.append(PhysicalBody(window, list(wall_points), display["wall_color"], restitution))

    building_message = f"Clica na zona azul para por pontos (maximo {maximum_points}), depois Pronto"
    message = Text(Point(*display["message_position"]), building_message)
    message.setTextColor(display["message_color"])
    message.draw(window)
    score = Text(Point(*display["score_position"]), "Tiros: 0   Acertos: 0   Pontos: 0")
    score.setTextColor(display["message_color"])
    score.draw(window)

    angle: float = physics["initial_angle"]
    speed: float = physics["initial_speed"]
    angle_step: float = physics["step_angle"]
    speed_step: float = physics["step_speed"]
    minimum_speed: float = physics["min_speed"]
    maximum_speed: float = physics["max_speed"]
    arrow_scale: float = physics["scale_arrow"]
    origin = Point(*character.hand())
    arrow = draw_bow(window, origin, angle, speed, arrow_scale, display["aim_color"], None)

    state = "building"
    points: list[tuple[float, float]] = []
    preview: list[Circle | Line] = []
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
                message.setText(building_message)
            score.setText(f"Tiros: {shots}   Acertos: {hits}   Pontos: {len(points)}")

        elif state == "building":
            if buttons["undo"].clicked(click) and len(points) > 0:
                preview.pop().undraw()
                points.pop()
                if len(points) > 0:
                    preview.pop().undraw()

            elif buttons["done"].clicked(click):
                for drawing in preview:
                    drawing.undraw()
                preview = []
                player_shape = PhysicalBody(window, points, display["shape_color"], restitution)
                shapes.append(player_shape)
                state = "playing"
                message.setText("Setas para mirar, espaco para disparar")

            elif click is not None and len(points) < maximum_points:
                click_x = click.getX()
                click_y = click.getY()
                inside = build_left <= click_x <= build_right and build_bottom <= click_y <= build_top
                far_enough = True
                if len(points) > 0:
                    last_x, last_y = points[-1]
                    far_enough = abs(click_x - last_x) + abs(click_y - last_y) >= minimum_point_distance
                if inside and far_enough:
                    if len(points) > 0:
                        edge = Line(Point(*points[-1]), click)
                        edge.setOutline(display["point_color"])
                        edge.draw(window)
                        preview.append(edge)
                    dot = Circle(click, physics["point_radius"])
                    dot.setFill(display["point_color"])
                    dot.draw(window)
                    preview.append(dot)
                    points.append((click_x, click_y))

            if state == "building" and len(points) >= 3:
                buttons["done"].activate()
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
            speed = min(maximum_speed, speed + speed_step)
            changed = True
        elif key == "Left":
            speed = max(minimum_speed, speed - speed_step)
            changed = True
        elif key == "space" and state == "playing":
            flying.append(Ball(window, ball_settings, Point(*character.hand()), angle, speed))
            shots += 1
            score.setText(f"Tiros: {shots}   Acertos: {hits}   Pontos: {len(points)}")

        if changed:
            arrow = draw_bow(window, origin, angle, speed, arrow_scale, display["aim_color"], arrow)

        for ball in flying[:]:
            ball.update(frame_time, shapes)

            if ball.x < window_left - ball.radius or ball.x > window_right + ball.radius:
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
            update(frames_per_second)
        except GraphicsError:
            return
    window.close()
