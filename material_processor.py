import cv2
import numpy as np
import os

def generate_maps(base_image_path, output_dir="outputs/"):
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # 1. Load the base diffuse (color) image
    diffuse = cv2.imread(base_image_path)
    if diffuse is None:
        raise FileNotFoundError(f"Could not load image at {base_image_path}")
        
    gray = cv2.cvtColor(diffuse, cv2.COLOR_BGR2GRAY)

    # ---------------------------------------------------------
    # 2. Generate displacement map (Height Map)
    # ---------------------------------------------------------
    # Create a smooth radial mask so the background stays flat and the center pushes up
    rows, cols = gray.shape
    X, Y = np.meshgrid(np.arange(cols), np.arange(rows))
    center_x, center_y = cols / 2, rows / 2
    dist = np.sqrt((X - center_x)**2 + (Y - center_y)**2)
    max_radius = min(cols, rows) / 2
    
    # Smooth fade out to black at the edges
    mask = np.clip(1.0 - (dist / max_radius)**2, 0, 1)
    
    # Apply mask and invert slightly if needed, but normally bright is high
    displacement = (gray * mask).astype(np.uint8)
    
    displacement_path = os.path.join(output_dir, "displacement_map.png")
    cv2.imwrite(displacement_path, displacement)

    # ---------------------------------------------------------
    # 3. Generate Normal Map (Using Sobel Edge Detection)
    # ---------------------------------------------------------
    sobel_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobel_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    sobel_x = cv2.normalize(sobel_x, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    sobel_y = cv2.normalize(sobel_y, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    z_channel = np.full(gray.shape, 255, dtype=np.uint8) 
    normal_map = cv2.merge([z_channel, sobel_y, sobel_x])
    normal_path = os.path.join(output_dir, "normal_map.png")
    cv2.imwrite(normal_path, normal_map)

    # ---------------------------------------------------------
    # 4. Generate Roughness Map
    # ---------------------------------------------------------
    inverted_gray = cv2.bitwise_not(gray)
    roughness_map = cv2.GaussianBlur(inverted_gray, (5, 5), 0)
    roughness_path = os.path.join(output_dir, "roughness_map.png")
    cv2.imwrite(roughness_path, roughness_map)
    
    return normal_path, roughness_path, displacement_path
