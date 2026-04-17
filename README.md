# AI-Driven PBR Material Generator & 3D WebGL Viewer

An automated pipeline that uses Generative AI (Pollinations AI) to create seamless base textures from simple text prompts, and procedural computer vision (OpenCV) algorithms to extract mathematically accurate Physically Based Rendering (PBR) maps. The project includes a real-time Three.js WebGL viewer for instant 3D validation.

## Features

- **Text-to-Texture Synthesis**: Instantly generate 2D base diffuse textures using simple text prompts.
- **Automated PBR Map Extraction**: Algorithmically generates `normal_map.png`, `displacement_map.png`, and `roughness_map.png` directly from the base image.
- **Micro-Surface Processing**: Uses Sobel edge detection to generate normal vectors and Gaussian blurring for physics-driven roughness.
- **Real-Time 3D Web Viewer**: Includes an integrated Three.js interface that maps the generated textures onto extreme 3D extrusion geometry with dynamic directional lighting.
- **Lightweight Architecture**: Fully functional via a Fast API python backend with zero reliance on monolithic offline 3D authoring suites.

## Tech Stack

*   **Backend Application:** Python, FastAPI, Uvicorn
*   **Computer Vision & Processing:** OpenCV (`opencv-python`), NumPy
*   **Generative AI Service:** Pollinations AI Inference Engine
*   **Frontend 3D Rendering:** HTML5, Vanilla JavaScript, Three.js (WebGL)

## Folder Structure

```text
/pbr_pipeline
│
├── outputs/                  # Auto-generated directory containing the extracted PBR maps
├── __pycache__/              # Python compilation cache
├── app.py                    # Main FastAPI server and routing logic
├── material_processor.py     # OpenCV computer vision logic for mapping feature extraction
├── create_dummy_image.py     # Fallback script for handling network AI timeouts
├── requirements.txt          # Python dependencies
├── sample_base.png           # Local persistent copy of the most recently generated base texture
└── README.md                 # This documentation file
```

## Setup & Installation

Follow these steps to set up the pipeline locally.

### 1. Prerequisites
Make sure you have Python 3.8+ installed. 

### 2. Install dependencies
Install the required packages using pip:
```bash
pip install -r requirements.txt
```

*(Note: It is highly recommended to use a Python virtual environment `.venv` to prevent dependency conflicts).*

### 3. Run the Application
Start the FastAPI server via Uvicorn:
```bash
uvicorn app:app --reload
```

## Usage Instructions

1. Start the server (as shown above).
2. To **generate a material**, you must send a POST request with a JSON payload to the `/api/generate-material` endpoint containing your desired `prompt`.
   
   Example (using cURL or Postman):
   ```bash
   curl -X POST "http://localhost:8000/api/generate-material" \
        -H "Content-Type: application/json" \
        -d '{"prompt": "seamless dark alien hive biomechanical wall texture"}'
   ```

3. Once the generation is complete, the maps will be saved in the `outputs/` folder.
4. To **view the material in 3D**, open your web browser and navigate to:
   `http://localhost:8000/viewer`
5. *Left-Click and Drag* in the browser viewer to orbit the 3D plane. The lighting will dynamically react to your 3D generated normal and displacement maps.

## Future Enhancements
- Implementation of AI-driven seamless tiling logic.
- Adjustable sliders in the web UI for OpenCV map extraction thresholds (e.g. Displacement strength).
- Support for direct `.glb` or `.obj` customized model rendering in the viewer.
