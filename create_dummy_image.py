import cv2
import numpy as np

print("Generating dummy sample_base.png...")

# Create a 512x512 image representing cobblestones/bricks (gray with dark lines)
img = np.full((512, 512, 3), 150, dtype=np.uint8) # Base gray

# Add some grid lines to simulate bricks/cobblestones
for x in range(0, 512, 128):
    cv2.line(img, (x, 0), (x, 512), (50, 50, 50), 4)
for y in range(0, 512, 64):
    cv2.line(img, (0, y), (512, y), (50, 50, 50), 4)

# Save it as sample_base.png
cv2.imwrite("sample_base.png", img)

print("Successfully created sample_base.png!")
