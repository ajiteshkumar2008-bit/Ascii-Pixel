import cv2
import numpy as np
import random
import math
import sys

# SETTINGS
IMAGE_PATH = "vaishnavi.jpg"
OUTPUT_PATH = "eye_animation.mp4"

WIDTH = 960
HEIGHT = 540
FPS = 30
DURATION = 8
DOT_SPACING = 8

# LOAD IMAGE
image = cv2.imread(IMAGE_PATH)

if image is None:
    print("Image not found!")
    sys.exit()

# Rotate if needed and crop/resize
image = cv2.resize(image, (WIDTH, HEIGHT))
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
gray = cv2.GaussianBlur(gray, (3, 3), 0)

# Create dot positions
particles = []
center_x = WIDTH // 2
center_y = HEIGHT // 2

for y in range(0, HEIGHT, DOT_SPACING):
    for x in range(0, WIDTH, DOT_SPACING):

        brightness = int(gray[y, x])

        if brightness > 35:

            angle = math.atan2(
                y - center_y,
                x - center_x
            )

            start_radius = random.randint(5, 35)

            start_x = center_x + math.cos(angle) * start_radius
            start_y = center_y + math.sin(angle) * start_radius

            delay = random.uniform(0, 1)

            particles.append({
                "sx": start_x,
                "sy": start_y,
                "x": x,
                "y": y,
                "brightness": brightness,
                "delay": delay
            })

# VIDEO WRITER
fourcc = cv2.VideoWriter_fourcc(*"mp4v")

video = cv2.VideoWriter(
    OUTPUT_PATH,
    fourcc,
    FPS,
    (WIDTH, HEIGHT)
)

# ANIMATION
for frame_number in range(FPS * DURATION):

    t = frame_number / FPS

    canvas = np.zeros(
        (HEIGHT, WIDTH, 3),
        dtype=np.uint8
    )

    # CENTRAL CIRCLE
    if t < 1.5:

        radius = int(15 + t * 12)

        cv2.circle(
            canvas,
            (center_x, center_y),
            radius,
            (255, 255, 255),
            2
        )

    # PARTICLE MOVEMENT
    for p in particles:

        progress = (t - p["delay"]) / 2.5
        progress = max(0, min(1, progress))

        progress = progress * progress * (3 - 2 * progress)

        x = int(
            p["sx"] +
            (p["x"] - p["sx"]) * progress
        )

        y = int(
            p["sy"] +
            (p["y"] - p["sy"]) * progress
        )

        brightness = p["brightness"]

        radius = 1 if brightness < 120 else 2

        cv2.circle(
            canvas,
            (x, y),
            radius,
            (brightness, brightness, brightness),
            -1,
            cv2.LINE_AA
        )

    # GLOW EFFECT
    glow = cv2.GaussianBlur(canvas, (0, 0), 5)

    canvas = cv2.addWeighted(
        canvas, 1.0,
        glow, 0.35,
        0
    )

    video.write(canvas)

video.release()

print("Video created:", OUTPUT_PATH)