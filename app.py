from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import urllib.request
import urllib.parse
import os
# Import the processor we wrote
from material_processor import generate_maps 

app = FastAPI(title="AI PBR Material Generator API")

# Ensure outputs directory exists
os.makedirs("outputs", exist_ok=True)

# Mount directories so the 3D Viewer can access the images
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")
app.mount("/static", StaticFiles(directory="."), name="static")

# Define the data structure we expect from the user
class GenerationRequest(BaseModel):
    prompt: str

# Helper function to run REAL AI Generation instantly via free API
def generate_ai_image(prompt: str) -> str:
    print(f"Generating REAL AI texture for: '{prompt}'...")
    safe_prompt = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{safe_prompt}?width=512&height=512&nologo=true"
    output_filename = "sample_base.png"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            data = response.read()
        with open(output_filename, 'wb') as out_file:
            out_file.write(data)
        return output_filename
    except Exception as e:
        print(f"Error generating AI image, falling back to dummy: {e}")
        # If download failed and file was deleted/corrupted, quickly rebuild the fallback!
        if not os.path.exists(output_filename) or os.path.getsize(output_filename) == 0:
            import cv2, numpy as np
            img = np.full((512, 512, 3), 150, dtype=np.uint8)
            for x in range(0, 512, 128): cv2.line(img, (x, 0), (x, 512), (50, 50, 50), 4)
            for y in range(0, 512, 64): cv2.line(img, (0, y), (512, y), (50, 50, 50), 4)
            cv2.imwrite(output_filename, img)
        return output_filename

@app.post("/api/generate-material")
async def create_material(request: GenerationRequest):
    base_image_path = generate_ai_image(request.prompt)
    normal_path, roughness_path, displacement_path = generate_maps(base_image_path, output_dir="outputs/")
    
    return {
        "status": "success",
        "material_files": {
            "diffuse_map": base_image_path,
            "normal_map": normal_path,
            "roughness_map": roughness_path,
            "displacement_map": displacement_path
        }
    }

@app.get("/viewer", response_class=HTMLResponse)
async def get_3d_viewer():
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>3D Image Shape Generator</title>
        <style>
            body { margin: 0; overflow: hidden; background-color: #1a1a1a; color: white; font-family: sans-serif; }
            #info { position: absolute; top: 10px; width: 100%; text-align: center; font-size: 1.2rem; pointer-events: none;}
            #instructions { position: absolute; bottom: 20px; width: 100%; text-align: center; color: #aaaaaa; pointer-events: none;}
        </style>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
    </head>
    <body>
        <div id="info">
            <h2>3D Extruded Shape Viewer</h2>
        </div>
        <div id="instructions">
            Left Click + Drag to rotate and see the TRUE 3D Height geometry!
        </div>
        <script>
            const scene = new THREE.Scene();
            const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
            
            const renderer = new THREE.WebGLRenderer({ antialias: true });
            renderer.setSize(window.innerWidth, window.innerHeight);
            renderer.physicallyCorrectLights = true;
            document.body.appendChild(renderer.domElement);

            const controls = new THREE.OrbitControls(camera, renderer.domElement);
            controls.enableDamping = true;
            controls.dampingFactor = 0.05;
            camera.position.z = 3;
            camera.position.y = -2; // Look at it closely from an angle
            controls.target.set(0, 0, 0);

            const ambientLight = new THREE.AmbientLight(0xffffff, 2.0); 
            scene.add(ambientLight);
            
            const dirLight = new THREE.DirectionalLight(0xffffff, 4.0);
            dirLight.position.set(5, 5, 5);
            scene.add(dirLight);

            const textureLoader = new THREE.TextureLoader();
            const ts = Date.now();
            
            const colorMap = textureLoader.load(`/static/sample_base.png?t=${ts}`);
            const normalMap = textureLoader.load(`/outputs/normal_map.png?t=${ts}`);
            const roughnessMap = textureLoader.load(`/outputs/roughness_map.png?t=${ts}`);
            // Load the newly generated Height Map!
            const displacementMap = textureLoader.load(`/outputs/displacement_map.png?t=${ts}`);

            const material = new THREE.MeshStandardMaterial({
                map: colorMap,
                normalMap: normalMap,
                roughnessMap: roughnessMap,
                displacementMap: displacementMap, 
                displacementScale: 1.5, // This literally pushes the vertices up into a 3D shape!
                metalness: 0.1,
                side: THREE.DoubleSide // Allow viewing from both sides
            });

            // Geometry: A flat plane, but highly subdivided (256x256 = 65,536 faces)
            // This is the secret to turning a 2D image into a literal 3D sculpt!
            const geometry = new THREE.PlaneGeometry(4, 4, 300, 300);
            const mesh = new THREE.Mesh(geometry, material);
            
            // Tilt the plane so you can instantly see the 3D peaks and valleys extruding out
            mesh.rotation.x = -Math.PI / 3;
            scene.add(mesh);

            function animate() {
                requestAnimationFrame(animate);
                controls.update(); 
                renderer.render(scene, camera);
            }
            animate();

            window.addEventListener('resize', () => {
                camera.aspect = window.innerWidth / window.innerHeight;
                camera.updateProjectionMatrix();
                renderer.setSize(window.innerWidth, window.innerHeight);
            });
        </script>
    </body>
    </html>
    """
    return html_content
