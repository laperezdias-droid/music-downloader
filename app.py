import os
import yt_dlp
from flask import Flask, request, render_template, send_file, jsonify, after_this_request
import uuid
import shutil

app = Flask(__name__)

# Carpeta para guardar descargas temporales
DOWNLOAD_FOLDER = 'downloads'
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# Opciones por defecto para yt-dlp
ydl_opts = {
    'format': 'bestaudio/best',
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '192',
    }],
    'outtmpl': os.path.join(DOWNLOAD_FOLDER, '%(title)s.%(ext)s'),
    'quiet': True,
}

@app.route('/')
def index():
    """Muestra la página principal (interfaz de usuario)"""
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def download():
    """Recibe la URL, descarga y convierte el audio a MP3"""
    data = request.get_json()
    url = data.get('url')
    if not url:
        return jsonify({'error': 'No URL provided'}), 400

    # Generar un ID único para el archivo y evitar conflictos
    unique_id = str(uuid.uuid4())[:8]
    
    # Opciones temporales con un ID único para el nombre del archivo
    temp_opts = ydl_opts.copy()
    temp_opts['outtmpl'] = os.path.join(DOWNLOAD_FOLDER, f'%(title)s_{unique_id}.%(ext)s')

    try:
        with yt_dlp.YoutubeDL(temp_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            # Buscar el archivo descargado (puede ser .mp3, .webm, etc.)
            base_filename = ydl.prepare_filename(info)
            # Ajustar la extensión a .mp3
            mp3_filename = base_filename.replace('.webm', '.mp3').replace('.m4a', '.mp3')
            
            if not os.path.exists(mp3_filename):
                return jsonify({'error': 'File not found after download'}), 500
            
            # Enviar el archivo al navegador
            return send_file(mp3_filename, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)