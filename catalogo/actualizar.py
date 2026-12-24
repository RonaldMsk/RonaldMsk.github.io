"""Mantiene canciones.js, el catálogo que usa la página.

    python actualizar.py                 rehace el catálogo (quita lo que ya no existe)
    python actualizar.py --nuevas        lee solo las listas recién agregadas a listas.json
    python actualizar.py --ampliar 150   revisa 150 cuentas nuevas y suma sus canciones

Abre el navegador y espera a que termine. Con --no-abrir solo muestra la dirección.
"""
import argparse
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI.parent / 'canciones.js'
PUERTO = 8766
ORIGEN = f'http://127.0.0.1:{PUERTO}'
ARCHIVOS = {
    '/': (AQUI / 'leer.html', 'text/html'),
    '/listas.json': (AQUI / 'listas.json', 'application/json'),
    '/cuentas.json': (AQUI / 'cuentas.json', 'application/json'),
    '/revisadas.json': (AQUI / 'revisadas.json', 'application/json'),
    '/canciones.js': (SALIDA, 'text/javascript'),
}


def cuantas_hay():
    try:
        texto = SALIDA.read_text(encoding='utf-8')
        return len(json.loads(texto[texto.index('{'):texto.rindex('}') + 1])['canciones'])
    except (OSError, ValueError, KeyError):
        return 0


def guardar(datos):
    nuevas, antes = len(datos['catalogo']['canciones']), cuantas_hay()
    if nuevas < max(1, antes * 0.7):  # una mala conexión no debe borrar el catálogo
        return f'NO se guardó: salieron {nuevas} canciones y antes había {antes}.'
    texto = json.dumps(datos['catalogo'], ensure_ascii=False, separators=(',', ':')).replace('],["', '],\n["')
    SALIDA.write_text('window.CATALOGO = ' + texto + ';\n', encoding='utf-8', newline='\n')
    for nombre in ('cuentas', 'revisadas'):
        (AQUI / f'{nombre}.json').write_text(json.dumps(datos[nombre], indent=0) + '\n', encoding='utf-8', newline='\n')
    return f'Listo: {nuevas} canciones guardadas (antes {antes}). Ya puedes cerrar esta pestaña.'


class Servidor(BaseHTTPRequestHandler):
    def responder(self, codigo, cuerpo, tipo='text/plain'):
        self.send_response(codigo)
        self.send_header('Content-Type', tipo + '; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        archivo, tipo = ARCHIVOS.get(self.path.split('?')[0], (None, None))
        if not archivo or not archivo.exists():
            return self.responder(404, b'No existe')
        self.responder(200, archivo.read_bytes(), tipo)

    def do_POST(self):
        if self.path != '/guardar' or self.headers.get('Origin') != ORIGEN:
            return self.responder(403, b'No permitido')
        mensaje = guardar(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
        print(mensaje)
        self.responder(200, mensaje.encode('utf-8'))
        Thread(target=self.server.shutdown).start()

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    opciones = argparse.ArgumentParser(description='Mantiene el catálogo de canciones')
    opciones.add_argument('--ampliar', type=int, default=0, metavar='N', help='revisa N cuentas nuevas y suma sus canciones')
    opciones.add_argument('--nuevas', action='store_true', help='lee solo las listas que aún no se han leído')
    opciones.add_argument('--no-abrir', action='store_true', help='no abre el navegador')
    op = opciones.parse_args()
    direccion = ORIGEN + '/' + ('?nuevas=1' if op.nuevas else f'?ampliar={op.ampliar}' if op.ampliar else '')
    servidor = ThreadingHTTPServer(('127.0.0.1', PUERTO), Servidor)
    print(f'Abre {direccion} si no se abre solo. Para detenerlo: Ctrl+C', flush=True)
    if not op.no_abrir:
        webbrowser.open(direccion)
    servidor.serve_forever()
