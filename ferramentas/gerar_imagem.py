"""Gerador de imagem LOCAL e gratuito (OpenVINO GenAI + FLUX.1-schnell int4, GPU Intel Arc).
Uso: ferramentas\\.venv-imagem\\Scripts\\python.exe ferramentas\\gerar_imagem.py saida.png "prompt" [largura altura passos seed]
Padrao vertical 768x1344, 4 passos."""
import sys, time
import openvino_genai as og
from PIL import Image

MODELO = r'C:\Users\namor\videos-geopolitica\modelos_ia\flux-schnell-int4-ov'
ESTILO = ('vibrant digital caricature illustration, Pixar-like cartoon style, warm cinematic lighting, '
          'highly detailed painted background, expressive faces, vertical composition, ')

def main():
    out, prompt = sys.argv[1], sys.argv[2]
    w = int(sys.argv[3]) if len(sys.argv) > 3 else 768
    h = int(sys.argv[4]) if len(sys.argv) > 4 else 1344
    passos = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    seed = int(sys.argv[6]) if len(sys.argv) > 6 else 42
    t = time.time()
    pipe = og.Text2ImagePipeline(MODELO, 'GPU', CACHE_DIR=MODELO + r'\\_cache')
    print('carregou', round(time.time() - t, 1), 's'); t = time.time()
    img = pipe.generate(ESTILO + prompt, width=w, height=h, num_inference_steps=passos,
                        rng_seed=seed)
    Image.fromarray(img.data[0]).save(out)
    print('gerou', round(time.time() - t, 1), 's ->', out)

if __name__ == '__main__':
    main()
